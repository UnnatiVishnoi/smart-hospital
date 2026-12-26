"""AI Biomedical Maintenance Assistant service.

Uses an OpenAI-compatible provider (Groq by default) configured entirely through
environment variables, with a deterministic offline fallback built from the
application's own database. Never sends the entire database to the provider.
"""
import json
import os
import urllib.error
import urllib.request
from datetime import timedelta

from django.utils import timezone

from smart_hospital.permissions import effective_permissions
from smart_hospital.services.qr import get_upcoming_maintenance
from smart_hospital.services.retrieval import retrieve_documents

SAFETY_DISCLAIMER = (
    "This assistant provides maintenance information only. It does not provide patient "
    "diagnoses and cannot independently approve equipment safety for clinical use."
)

SYSTEM_PROMPT = (
    "You are the SmartHospital biomedical maintenance assistant. "
    "Answer only using the provided scoped equipment and document context. "
    "Do not invent data, do not provide patient diagnoses, and do not independently "
    "approve equipment safety for clinical use. Cite specific equipment references "
    "and document names when you use them. If context is insufficient, state that clearly."
)


class AIProviderError(Exception):
    pass


def _env_int(name, default):
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def ai_config():
    return {
        'api_key': os.getenv('AI_API_KEY', '').strip(),
        'base_url': os.getenv('AI_BASE_URL', 'https://api.groq.com/openai/v1').strip().rstrip('/'),
        'model': os.getenv('AI_MODEL', 'llama-3.1-8b-instant').strip(),
        'timeout': _env_int('AI_TIMEOUT_SECONDS', 8),
        'max_context_chars': _env_int('AI_MAX_CONTEXT_CHARS', 6000),
        'rate_limit_per_hour': _env_int('AI_RATE_LIMIT_PER_HOUR', 30),
    }


def provider_status():
    cfg = ai_config()
    return {
        'configured': bool(cfg['api_key']),
        'provider': 'groq-compatible' if cfg['api_key'] else 'offline',
        'model': cfg['model'] if cfg['api_key'] else 'deterministic-fallback-v1',
        'timeout_seconds': cfg['timeout'],
        'rate_limit_per_hour': cfg['rate_limit_per_hour'],
        'offline_fallback': True,
        'disclaimer': SAFETY_DISCLAIMER,
    }


def check_rate_limit(user):
    """Multi-worker-safe per-user hourly limit based on stored user messages."""
    from smart_hospital.models import AssistantMessage

    cfg = ai_config()
    since = timezone.now() - timedelta(hours=1)
    used = AssistantMessage.objects.filter(
        role='user',
        conversation__user=user,
        created_at__gte=since,
    ).count()
    return used < cfg['rate_limit_per_hour'], max(0, cfg['rate_limit_per_hour'] - used)


def safety_guard(question):
    """Refuse patient diagnosis and autonomous safety approval requests."""
    q = (question or '').lower()
    diagnosis_terms = ['patient', 'diagnose', 'diagnosis', 'symptom', 'treatment', 'medical advice']
    approval_terms = ['approve equipment safety', 'certify safe', 'clear for clinical use', 'authorize use']
    if any(t in q for t in diagnosis_terms + approval_terms):
        return (
            "I cannot provide patient diagnoses or independently approve equipment safety for clinical use. "
            + SAFETY_DISCLAIMER
        )
    return None


def _short(text, limit=400):
    s = (text or '').replace('\r', ' ').replace('\n', ' ')
    return s[:limit] + ('…' if len(s) > limit else '')


def build_equipment_context(user, equipment_id=None, limit=8):
    """Return a permission-filtered, bounded equipment data bundle with citations."""
    from equipement.models import Equipement
    from maintenance.models import BonTravail, DemandeIntervention

    perms = effective_permissions(user)
    if not ({'eq:viewList', 'eq:viewDetail'} & perms):
        return [], []

    qs = Equipement.objects.filter(archive=False).select_related('lieu', 'fabricant', 'modele')
    if equipment_id is not None:
        if 'eq:viewDetail' not in perms:
            return [], []
        qs = qs.filter(pk=equipment_id)
    qs = qs.order_by('designation')[:limit]

    context = []
    citations = []
    for eq in qs:
        latest = eq.statuts.order_by('-dateChangement').first()
        di_qs = DemandeIntervention.objects.filter(equipement=eq, archive=False).order_by('-date_creation')
        bt_qs = BonTravail.objects.filter(demande_intervention__equipement=eq, archive=False).order_by('-date_assignation')
        di_items = [
            {'id': d.id, 'name': d.nom, 'status': d.statut, 'date': d.date_creation.date().isoformat(),
             'comment': _short(d.commentaire, 180)}
            for d in di_qs[:6]
        ] if 'di:viewList' in perms else []
        bt_items = [
            {'id': b.id, 'name': b.nom, 'status': b.statut, 'type': b.type,
             'date': (b.date_assignation or b.date_prevue).date().isoformat() if (b.date_assignation or b.date_prevue) else None,
             'diagnostic': _short(b.diagnostic, 180)}
            for b in bt_qs[:6]
        ] if 'bt:viewList' in perms else []
        entry = {
            'id': eq.id,
            'reference': eq.reference,
            'designation': eq.designation,
            'location': eq.lieu.nomLieu if eq.lieu_id else None,
            'purchase_price': str(eq.prixAchat) if eq.prixAchat is not None else None,
            'status': latest.statut if latest else 'UNKNOWN',
            'intervention_requests': di_items,
            'work_orders': bt_items,
            'upcoming_maintenance': get_upcoming_maintenance(eq)[:5],
        }
        context.append(entry)
        citations.append({
            'type': 'equipment',
            'id': eq.id,
            'label': f"{eq.designation}" + (f" ({eq.reference})" if eq.reference else ''),
            'url': f'/EquipmentDetail/{eq.id}' if 'eq:viewDetail' in perms else None,
            'snippet': f"Status: {entry['status']} · {len(di_items)} recent requests · {len(bt_items)} recent work orders",
        })
    return context, citations


def _repair_costs(user, equipment_context):
    """Compute documented consumable repair costs from confirmed work-order usage."""
    from stock.models import PorterSur
    from maintenance.models import BonTravailConsommable

    costs = {}
    for eq in equipment_context:
        total = 0.0
        lines = BonTravailConsommable.objects.filter(
            bon_travail__demande_intervention__equipement_id=eq['id'],
            bon_travail__archive=False,
            estConfirme=True,
        ).select_related('consommable')
        for line in lines:
            price = (
                PorterSur.objects.filter(consommable=line.consommable)
                .order_by('-date_reference_prix')
                .values_list('prix_unitaire', flat=True)
                .first()
            )
            if price is not None:
                total += float(price) * line.quantite_utilisee
        costs[eq['id']] = round(total, 2)
    return costs


def deterministic_answer(question, context, doc_citations):
    """Offline deterministic answer derived strictly from scoped database records."""
    q = (question or '').lower()
    if not context and not doc_citations:
        return (
            "No equipment or document data is available for your current permissions. "
            + SAFETY_DISCLAIMER,
            [],
        )

    lines = []
    equipment_citations = []

    def eq_cite(eq, note=''):
        equipment_citations.append({
            'type': 'equipment',
            'id': eq['id'],
            'label': f"{eq['designation']}" + (f" ({eq['reference']})" if eq.get('reference') else ''),
            'url': f"/EquipmentDetail/{eq['id']}",
            'snippet': note,
        })

    # Document-specific question
    if any(k in q for k in ['manual', 'document', 'notice', 'procedure', 'pdf', 'certificate', 'calibration']):
        if doc_citations:
            lines.append("Relevant uploaded documents found:")
            for d in doc_citations:
                lines.append(f"- {d['label']} ({d.get('document_type', 'document')}): {_short(d['snippet'], 260)}")
        else:
            lines.append("No matching uploaded documents or manuals were found in accessible equipment records.")

    # Named equipment matching
    named = [e for e in context if any(
        token in (e['designation'] + ' ' + (e.get('reference') or '')).lower()
        for token in [w for w in q.split() if len(w) >= 4]
    )]
    focus = named[:3] if named else context[:5]

    if any(k in q for k in ['cost', 'price', 'repair', 'spare', 'expense', 'budget']):
        costs = _repair_costs(None, focus)
        if costs and any(v > 0 for v in costs.values()):
            lines.append("Documented consumable repair costs (confirmed work-order usage only):")
            for e in focus:
                if costs.get(e['id'], 0) > 0:
                    lines.append(f"- {e['designation']}: {costs[e['id']]:,.2f} (currency as recorded in purchase records)")
                    eq_cite(e, f"Confirmed consumable cost {costs[e['id']]:,.2f}")
        else:
            lines.append("No confirmed consumable repair costs are recorded for the selected equipment.")
        lines.append("Purchase prices are not included in repair costs.")

    if any(k in q for k in ['overdue', 'upcoming', 'due', 'scheduled', 'preventive']):
        due = [
            (e, pm) for e in context for pm in e.get('upcoming_maintenance', [])
            if pm.get('is_overdue') or pm.get('due_date')
        ]
        if due:
            lines.append("Overdue and upcoming preventive maintenance:")
            for e, pm in due[:10]:
                state = 'OVERDUE' if pm['is_overdue'] else 'upcoming'
                lines.append(f"- {e['designation']} — {pm['plan_name']}: {pm['detail']} ({state})")
                eq_cite(e, f"{pm['plan_name']} — {pm['detail']}")
        else:
            lines.append("No upcoming or overdue preventive maintenance thresholds were found.")

    if any(k in q for k in ['repeat', 'pattern', 'frequent', 'failure', 'breakdown', 'history']):
        ranked = sorted(context, key=lambda e: len(e.get('intervention_requests', [])), reverse=True)
        if any(e.get('intervention_requests') for e in ranked):
            lines.append("Failure history and repeated breakdown patterns (observed records):")
            for e in ranked[:5]:
                dis = e.get('intervention_requests', [])
                if dis:
                    recent = '; '.join(f"{d['date']} {d['status']}" for d in dis[:3])
                    lines.append(f"- {e['designation']}: {len(dis)} recent intervention request(s) [{recent}]")
                    eq_cite(e, f"{len(dis)} recent intervention request(s)")
        else:
            lines.append("No intervention request history is available for the selected equipment.")

    if any(k in q for k in ['list', 'equipment', 'status', 'summary', 'overview', 'registered']):
        lines.append(f"Registered equipment overview ({len(context)} shown):")
        for e in focus:
            lines.append(f"- {e['designation']}" + (f" [{e['reference']}]" if e.get('reference') else '')
                         + f" — status: {e['status']}" + (f" — location: {e['location']}" if e.get('location') else ''))
            eq_cite(e, f"Status: {e['status']}")

    if not lines:
        lines.append(
            "I can answer questions about registered equipment, maintenance history, "
            "repeated failures, overdue or upcoming preventive maintenance, repair costs, "
            "and uploaded manuals. Please refine your question."
        )

    lines.append(f"Mode: deterministic offline analysis. {SAFETY_DISCLAIMER}")
    return '\n'.join(lines), _dedupe_citations(equipment_citations + doc_citations)


def _dedupe_citations(items):
    seen = set()
    citations = []
    for c in items:
        key = (c['type'], c['id'], c.get('chunk'))
        if key not in seen:
            seen.add(key)
            citations.append(c)
    return citations[:8]


def call_provider(question, context, doc_citations, history=None):
    """Call an OpenAI-compatible chat completions endpoint with a strict timeout."""
    cfg = ai_config()
    if not cfg['api_key']:
        raise AIProviderError('AI API key is not configured')

    bundle = {
        'equipment': context,
        'documents': [
            {'document': d['label'], 'equipment': d.get('equipment_designation'), 'excerpt': d['snippet'][:600]}
            for d in doc_citations
        ],
    }
    payload = json.dumps({
        'model': cfg['model'],
        'temperature': 0.2,
        'max_tokens': 700,
        'messages': [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            *[
                {'role': m.role, 'content': _short(m.content, 600)}
                for m in (history or [])[-6:]
            ],
            {
                'role': 'user',
                'content': (
                    f"Question: {question[:1500]}\n\n"
                    f"Scoped context (JSON, truncated): {json.dumps(bundle, default=str)[:cfg['max_context_chars']]}"
                ),
            },
        ],
    }).encode('utf-8')

    url = f"{cfg['base_url']}/chat/completions"
    request = urllib.request.Request(
        url, data=payload, method='POST',
        headers={'Content-Type': 'application/json', 'Authorization': f"Bearer {cfg['api_key']}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=cfg['timeout']) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        answer = (data.get('choices') or [{}])[0].get('message', {}).get('content', '').strip()
        if not answer:
            raise AIProviderError('Empty response from AI provider')
        return answer, f"openai-compatible:{cfg['model']}"
    except urllib.error.HTTPError as exc:
        raise AIProviderError(f"Provider returned HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise AIProviderError(f"Provider unavailable ({type(exc).__name__})") from exc
    except (ValueError, KeyError) as exc:
        raise AIProviderError('Invalid provider response') from exc


def answer_question(user, question, equipment_id=None, history=None):
    """Main entry point: permission-scoped, rate-limited, timeout-protected answer."""
    question = (question or '').strip()
    if not question:
        raise ValueError('Question is required.')
    if len(question) > 2000:
        raise ValueError('Question is too long (maximum 2000 characters).')

    guard = safety_guard(question)
    if guard:
        return {'answer': guard, 'citations': [], 'provider': 'safety-guard', 'model': 'safety-guard',
                'fallback_reason': None}

    allowed, _ = check_rate_limit(user)
    if not allowed:
        raise PermissionError('Rate limit exceeded. Please try again later.')

    context, equipment_citations = build_equipment_context(user, equipment_id=equipment_id)
    doc_citations = retrieve_documents(question, user, top_k=3)
    citations = equipment_citations[:5] + doc_citations

    cfg = ai_config()
    if cfg['api_key']:
        try:
            answer, provider = call_provider(question, context, doc_citations, history=history)
            return {'answer': answer, 'citations': citations, 'provider': provider,
                    'model': cfg['model'], 'fallback_reason': None}
        except AIProviderError as exc:
            answer, offline_citations = deterministic_answer(question, context, doc_citations)
            return {
                'answer': answer,
                'citations': offline_citations,
                'provider': 'offline',
                'model': 'deterministic-fallback-v1',
                'fallback_reason': str(exc),
            }

    answer, offline_citations = deterministic_answer(question, context, doc_citations)
    return {
        'answer': answer,
        'citations': offline_citations,
        'provider': 'offline',
        'model': 'deterministic-fallback-v1',
        'fallback_reason': 'AI_API_KEY is not configured',
    }
