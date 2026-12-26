"""Tests for Stage 2 — AI Biomedical Maintenance Assistant."""
import io
import json
import urllib.error

import pytest
from rest_framework.test import APIRequestFactory

from donnees.models import Document, TypeDocument
from equipement.models import DocumentEquipement
from smart_hospital.api.ai_views import (
    AssistantQueryView,
    AssistantStatusView,
    ConversationListView,
    DocumentIndexView,
)
from smart_hospital.models import AssistantConversation, AssistantMessage, DocumentIndex
from smart_hospital.services.ai import answer_question, build_equipment_context
from smart_hospital.services.retrieval import retrieve_documents
from tests.factories import EquipementFactory, UtilisateurFactory


@pytest.fixture
def user():
    u = UtilisateurFactory()
    from utilisateur.models import Permission, RolePermission
    for code in ['eq:viewList', 'eq:viewDetail', 'sh:assistant.use', 'di:viewList', 'bt:viewList']:
        p, _ = Permission.objects.get_or_create(nomPermission=code)
        RolePermission.objects.get_or_create(role=u.role, permission=p)
    return u


@pytest.fixture
def equipment():
    return EquipementFactory(designation='Ventilator V500', reference='VENT-500')


def call(view, user, method='get', data=None, **kwargs):
    req = getattr(APIRequestFactory(), method)('/api/smart-hospital/assistant/', data or {}, format='json')
    req.api_user = user
    return view.as_view()(req, **kwargs)


@pytest.mark.django_db
def test_offline_fallback_without_api_key(user, equipment, monkeypatch):
    monkeypatch.delenv('AI_API_KEY', raising=False)
    res = answer_question(user, 'List registered equipment and their status')
    assert res['provider'] == 'offline'
    assert res['model'] == 'deterministic-fallback-v1'
    assert 'Ventilator V500' in res['answer']
    assert any(c['type'] == 'equipment' and c['id'] == equipment.id for c in res['citations'])
    assert 'does not provide patient diagnoses' in res['answer']


@pytest.mark.django_db
def test_provider_success_and_scoped_context(user, equipment, monkeypatch):
    monkeypatch.setenv('AI_API_KEY', 'test-only-key')
    monkeypatch.setenv('AI_BASE_URL', 'https://api.example.invalid/v1')
    captured = {}

    class FakeResponse:
        def read(self):
            return json.dumps({'choices': [{'message': {'content': 'Summary from provider'}}]}).encode()
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def fake_urlopen(request, timeout=None):
        captured['payload'] = json.loads(request.data)
        captured['timeout'] = timeout
        return FakeResponse()

    monkeypatch.setattr('urllib.request.urlopen', fake_urlopen)
    res = answer_question(user, 'What is the status of Ventilator V500?')
    assert res['provider'].startswith('openai-compatible:')
    assert res['answer'] == 'Summary from provider'
    assert captured['timeout'] == 8
    user_content = captured['payload']['messages'][-1]['content']
    assert 'Ventilator V500' in user_content
    assert len(user_content) < 7000


@pytest.mark.django_db
def test_provider_failure_falls_back_deterministically(user, equipment, monkeypatch):
    monkeypatch.setenv('AI_API_KEY', 'test-only-key')

    def failing_urlopen(request, timeout=None):
        raise urllib.error.URLError('connection refused')

    monkeypatch.setattr('urllib.request.urlopen', failing_urlopen)
    res = answer_question(user, 'List equipment and show overdue maintenance')
    assert res['provider'] == 'offline'
    assert 'fallback_reason' in res and 'URLError' in res['fallback_reason']
    assert res['citations']


@pytest.mark.django_db
def test_permission_enforcement_for_assistant(user, equipment):
    no_perm = UtilisateurFactory()
    assert call(AssistantQueryView, no_perm, 'post', {'question': 'List equipment'}).status_code == 403
    assert call(AssistantStatusView, no_perm).status_code == 403
    assert call(DocumentIndexView, no_perm, 'post').status_code == 403
    assert call(AssistantQueryView, user, 'post', {'question': ''}).status_code == 400
    assert call(AssistantStatusView, user).data['configured'] is False


@pytest.mark.django_db
def test_equipment_context_respects_permissions(user, equipment):
    context, citations = build_equipment_context(user)
    assert len(context) == 1 and context[0]['id'] == equipment.id
    assert len(citations) == 1

    limited = UtilisateurFactory()
    from utilisateur.models import Permission, RolePermission
    p, _ = Permission.objects.get_or_create(nomPermission='sh:assistant.use')
    RolePermission.objects.get_or_create(role=limited.role, permission=p)
    assert build_equipment_context(limited)[0] == []


@pytest.mark.django_db
def test_document_retrieval_and_citations(user, equipment, monkeypatch):
    monkeypatch.delenv('AI_API_KEY', raising=False)
    doc_type = TypeDocument.objects.create(nomTypeDocument='Manual')
    doc = Document.objects.create(nomDocument='Ventilator V500 service manual', typeDocument=doc_type)
    # Attach a simple in-memory text file without touching real media storage
    doc.cheminAcces.save('v500_manual.txt', io.BytesIO(b'Ventilator V500 alarm calibration procedure every 12 months'), save=True)
    DocumentEquipement.objects.create(equipement=equipment, document=doc)

    hits = retrieve_documents('calibration procedure', user)
    assert hits and hits[0]['id'] == doc.id
    assert 'alarm calibration' in hits[0]['snippet']
    assert hits[0]['type'] == 'document'
    assert DocumentIndex.objects.filter(document=doc).exists()

    res = answer_question(user, 'Search manual for calibration procedure')
    assert any(c['type'] == 'document' and c['id'] == doc.id for c in res['citations'])


@pytest.mark.django_db
def test_deterministic_answer_always_returns_tuple(user, equipment, monkeypatch):
    monkeypatch.delenv('AI_API_KEY', raising=False)
    res = answer_question(user, 'How does the maintenance module work?')
    assert isinstance(res['answer'], str) and isinstance(res['citations'], list)


@pytest.mark.django_db
def test_safety_guard_refuses_patient_diagnosis(user, equipment, monkeypatch):
    monkeypatch.delenv('AI_API_KEY', raising=False)
    res = answer_question(user, 'Can you diagnose my patient using ventilator readings?')
    assert res['provider'] == 'safety-guard'
    assert 'cannot provide patient diagnoses' in res['answer']
    assert res['citations'] == []


@pytest.mark.django_db
def test_rate_limit_and_conversation_history(user, equipment, monkeypatch):
    monkeypatch.delenv('AI_API_KEY', raising=False)
    monkeypatch.setenv('AI_RATE_LIMIT_PER_HOUR', '1')
    r1 = call(AssistantQueryView, user, 'post', {'question': 'List equipment'})
    assert r1.status_code == 200
    conv_id = r1.data['conversation_id']
    assert AssistantMessage.objects.filter(conversation_id=conv_id).count() == 2

    r2 = call(AssistantQueryView, user, 'post', {'question': 'Another question', 'conversation_id': conv_id})
    assert r2.status_code == 429

    conversations = call(ConversationListView, user).data['results']
    assert any(c['id'] == conv_id for c in conversations)
