"""QR code generation, label rendering and permission-scoped equipment lookup."""
import html
import io
import os
from datetime import date

from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from smart_hospital.permissions import user_has_permission


def qr_target_url(request, token):
    """URL encoded in the QR code; override with SH_PUBLIC_BASE_URL for LAN/mobile access."""
    base = os.getenv('SH_PUBLIC_BASE_URL', '').strip().rstrip('/')
    if base:
        return f"{base}/qr-scan?token={token}"
    return request.build_absolute_uri(f'/qr-scan?token={token}')


def build_qr_svg(content):
    """Return an SVG QR image for the given URL/text."""
    import qrcode
    import qrcode.image.svg

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(content)
    qr.make(fit=True)
    image = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    buffer = io.BytesIO()
    image.save(buffer)
    return buffer.getvalue().decode('utf-8')


def build_printable_label(equipment, token, qr_svg, target_url):
    """Return a self-contained, print-ready HTML label (no external assets)."""
    designation = html.escape(equipment.designation or '')
    reference = html.escape(equipment.reference or '—')
    location = html.escape(get_department(equipment) or (equipment.lieu.nomLieu if equipment.lieu_id else '—'))
    short_token = html.escape(token[:8])
    safe_url = html.escape(target_url, quote=True)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>QM Label — {designation}</title>
<style>
  @page {{ size: 80mm 50mm; margin: 0; }}
  body {{ font-family: Arial, Helvetica, sans-serif; margin: 0; padding: 6mm; width: 80mm; box-sizing: border-box; }}
  .label {{ border: 1px solid #222; border-radius: 4px; padding: 4mm; display: flex; gap: 4mm; align-items: center; }}
  .qr svg {{ width: 28mm; height: 28mm; display: block; }}
  .meta {{ flex: 1; min-width: 0; }}
  .brand {{ font-size: 9px; font-weight: bold; color: #5d5fef; letter-spacing: .06em; }}
  h1 {{ font-size: 13px; margin: 2px 0 4px; word-break: break-word; }}
  p {{ font-size: 10px; margin: 2px 0; color: #333; }}
  .foot {{ font-size: 8px; color: #666; margin-top: 4px; word-break: break-all; }}
</style></head><body>
<div class="label">
  <div class="qr">{qr_svg}</div>
  <div class="meta">
    <div class="brand">SMARTHOSPITAL · BIOMEDICAL EQUIPMENT</div>
    <h1>{designation}</h1>
    <p><strong>Ref:</strong> {reference}</p>
    <p><strong>Dept/Location:</strong> {location}</p>
    <div class="foot">ID: {short_token} · {safe_url}</div>
  </div>
</div>
</body></html>"""


def get_department(equipment):
    """Walk up the location hierarchy to find the department (root ancestor)."""
    if not equipment.lieu_id:
        return ''
    current = equipment.lieu
    root = current
    seen = set()
    while current.lieuParent_id and current.lieuParent_id not in seen:
        seen.add(current.lieuParent_id)
        current = current.lieuParent
        root = current
    return root.nomLieu


def _calendar_ordinal_to_iso(value):
    try:
        return date.fromordinal(int(value)).isoformat()
    except (ValueError, OverflowError, TypeError):
        return None


def get_upcoming_maintenance(equipment):
    """Derive upcoming/overdue preventive maintenance from existing counters and thresholds."""
    from equipement.models import Declencher

    today = timezone.localdate()
    items = []
    declenchements = Declencher.objects.select_related(
        'compteur', 'planMaintenance', 'planMaintenance__type_plan_maintenance'
    ).filter(compteur__equipement=equipment, planMaintenance__isnull=False)
    for d in declenchements:
        is_calendar = d.compteur.type == 'Calendaire'
        if is_calendar:
            due_date = _calendar_ordinal_to_iso(d.prochaineMaintenance)
            overdue = bool(due_date and date.fromisoformat(due_date) < today)
            detail = f"Due {due_date}" if due_date else 'Threshold date unavailable'
        else:
            due_date = None
            overdue = d.compteur.valeurCourante >= d.prochaineMaintenance
            detail = f"Threshold {d.prochaineMaintenance:g} {d.compteur.unite} (current {d.compteur.valeurCourante:g})"
        items.append({
            'plan_name': d.planMaintenance.nom,
            'plan_type': d.planMaintenance.type_plan_maintenance.libelle,
            'counter_name': d.compteur.nomCompteur,
            'due_date': due_date,
            'detail': detail,
            'is_overdue': overdue,
            'anticipation_days': d.anticipationJours,
        })
    items.sort(key=lambda x: (not x['is_overdue'], x['due_date'] or '9999-12-31'))
    return items[:10]


def get_calibration_status(equipment):
    """Return explicit calibration record or fall back to calibration certificate documents."""
    calibration = getattr(equipment, 'calibration', None)
    if calibration is not None:
        return {
            'status': calibration.status,
            'last_calibration_date': calibration.last_calibration_date.isoformat() if calibration.last_calibration_date else None,
            'next_calibration_date': calibration.next_calibration_date.isoformat() if calibration.next_calibration_date else None,
            'certificate': calibration.certificate.nomDocument if calibration.certificate_id else None,
            'notes': calibration.notes,
            'source': 'calibration_record',
        }
    cert = equipment.documents.filter(
        Q(typeDocument__nomTypeDocument__icontains='calibrat') | Q(nomDocument__icontains='calibrat')
    ).order_by('-id').first()
    if cert:
        return {
            'status': 'certificate_on_file',
            'last_calibration_date': None,
            'next_calibration_date': None,
            'certificate': cert.nomDocument,
            'certificate_id': cert.id,
            'notes': 'Calibration certificate found among equipment documents; no scheduled date recorded.',
            'source': 'document',
        }
    return {
        'status': 'unknown',
        'last_calibration_date': None,
        'next_calibration_date': None,
        'certificate': None,
        'notes': 'No calibration record or certificate available.',
        'source': 'none',
    }


def build_equipment_lookup(equipment, user):
    """Permission-scoped equipment profile for an authenticated QR scan."""
    latest = equipment.statuts.order_by('-dateChangement').first()
    permissions = {
        'can_create_breakdown_request': user_has_permission(user, 'di:create'),
        'can_view_equipment_details': user_has_permission(user, 'eq:viewDetail'),
        'can_edit_calibration': user_has_permission(user, 'eq:edit'),
    }
    di_history = []
    bt_history = []
    if user_has_permission(user, 'di:viewList'):
        di_history = [
            {'id': d.id, 'name': d.nom, 'status': d.statut, 'date': d.date_creation.isoformat()}
            for d in equipment.demandes_intervention.filter(archive=False)
            .order_by('-date_creation')[:10]
        ]
    if user_has_permission(user, 'bt:viewList'):
        bt_history = [
            {
                'id': b.id, 'name': b.nom, 'status': b.statut, 'type': b.type,
                'date': (b.date_assignation or b.date_prevue).isoformat()
                if (b.date_assignation or b.date_prevue) else None,
            }
            for b in equipment.demandes_intervention.filter(archive=False)
            .filter(bons_travail__archive=False)
            .prefetch_related('bons_travail')
            .order_by('-date_creation')[:10]
            for b in b.bons_travail.all()[:3]
        ][:10]

    return {
        'equipment_id': equipment.id,
        'designation': equipment.designation,
        'reference': equipment.reference,
        'serial_number': equipment.numSerie,
        'equipment_type': equipment.type,
        'location': equipment.lieu.nomLieu if equipment.lieu_id else None,
        'department': get_department(equipment),
        'manufacturer': equipment.fabricant.nom if equipment.fabricant_id else None,
        'model': equipment.modele.nom if equipment.modele_id else None,
        'image_url': equipment.lienImage.url if equipment.lienImage else None,
        'status': latest.statut if latest else 'UNKNOWN',
        'status_changed_at': latest.dateChangement.isoformat() if latest else None,
        'calibration': get_calibration_status(equipment),
        'upcoming_maintenance': get_upcoming_maintenance(equipment),
        'maintenance_history': {
            'intervention_requests': di_history,
            'work_orders': bt_history,
            'restricted': not (user_has_permission(user, 'di:viewList') or user_has_permission(user, 'bt:viewList')),
        },
        'permissions': permissions,
        'profile_url': f'/EquipmentDetail/{equipment.id}' if user_has_permission(user, 'eq:viewDetail') else None,
    }
