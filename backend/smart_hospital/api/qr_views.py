"""QR equipment tracking API views (Stage 1)."""
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from equipement.models import Equipement
from maintenance.models import DemandeIntervention
from smart_hospital.models import EquipmentCalibration, EquipmentQRToken
from smart_hospital.permissions import (
    audit_event,
    get_api_user,
    require_permissions,
    user_has_permission,
)
from smart_hospital.serializers import EquipmentCalibrationSerializer, EquipmentQRTokenSerializer
from smart_hospital.services.qr import (
    build_equipment_lookup,
    build_printable_label,
    build_qr_svg,
    qr_target_url,
)


def _can_view_equipment(user):
    return user_has_permission(user, 'eq:viewList') or user_has_permission(user, 'sh:qr.view')


def _get_or_create_token(equipment):
    token, _ = EquipmentQRToken.objects.get_or_create(equipment=equipment)
    return token


class QREquipmentListView(APIView):
    """List QR labels for equipment visible to the authenticated user."""

    @require_permissions('eq:viewList')
    def get(self, request):
        user = get_api_user(request)
        search = request.query_params.get('search', '').strip()
        qs = Equipement.objects.filter(archive=False).select_related('lieu', 'fabricant', 'modele')
        if search:
            qs = qs.filter(
                Q(designation__icontains=search)
                | Q(reference__icontains=search)
                | Q(numSerie__icontains=search)
                | Q(lieu__nomLieu__icontains=search)
            )
        equipment_ids = list(qs.values_list('id', flat=True)[:200])
        tokens = (
            EquipmentQRToken.objects.filter(equipment_id__in=equipment_ids)
            .select_related('equipment', 'equipment__lieu')
        )
        existing = {t.equipment_id: t for t in tokens}
        results = []
        for eq in qs.filter(id__in=equipment_ids):
            token = existing.get(eq.id) or _get_or_create_token(eq)
            results.append(EquipmentQRTokenSerializer(token).data)
        return Response({'count': len(results), 'results': results})


class QREquipmentDetailView(APIView):
    """Get or generate the stable QR token for one equipment."""

    @require_permissions('eq:viewList')
    def get(self, request, equipment_id):
        user = get_api_user(request)
        equipment = get_object_or_404(Equipement, pk=equipment_id, archive=False)
        token = _get_or_create_token(equipment)
        data = EquipmentQRTokenSerializer(token).data
        data['qr_image_url'] = f'/api/smart-hospital/qr/{equipment.id}/image/'
        data['label_url'] = f'/api/smart-hospital/qr/{equipment.id}/label/'
        data['scan_url'] = qr_target_url(request, token.token)
        audit_event(user, 'qr_label_generated', 'equipment', equipment.id, {'token_prefix': token.token[:8]})
        return Response(data)


class QRImageView(APIView):
    """Return the QR code as an inline SVG image."""

    @require_permissions('eq:viewList')
    def get(self, request, equipment_id):
        equipment = get_object_or_404(Equipement, pk=equipment_id, archive=False)
        token = _get_or_create_token(equipment)
        svg = build_qr_svg(qr_target_url(request, token.token))
        response = HttpResponse(svg, content_type='image/svg+xml')
        response['Cache-Control'] = 'private, max-age=300'
        return response


class QRLabelView(APIView):
    """Download a printable QR label for one equipment."""

    @require_permissions('eq:viewList')
    def get(self, request, equipment_id):
        equipment = get_object_or_404(Equipement, pk=equipment_id, archive=False)
        token = _get_or_create_token(equipment)
        url = qr_target_url(request, token.token)
        svg = build_qr_svg(url)
        label = build_printable_label(equipment, token.token, svg, url)
        response = HttpResponse(label, content_type='text/html; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="qr-label-{equipment.id}.html"'
        return response


class QRPrintSheetView(APIView):
    """Printable multi-label sheet for all visible equipment."""

    @require_permissions('eq:viewList')
    def get(self, request):
        qs = Equipement.objects.filter(archive=False).select_related('lieu').order_by('designation')[:100]
        labels = []
        for eq in qs:
            token = _get_or_create_token(eq)
            url = qr_target_url(request, token.token)
            labels.append(build_printable_label(eq, token.token, build_qr_svg(url), url))
        html_doc = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<title>SmartHospital QR Labels</title><style>'
            '@page { size: A4; margin: 10mm; } body { font-family: Arial, sans-serif; }'
            '.sheet { display: flex; flex-wrap: wrap; gap: 6mm; }'
            '.sheet > html, .sheet > div { page-break-inside: avoid; }'
            'iframe { border: 0; width: 80mm; height: 50mm; }'
            '</style></head><body><div class="sheet">'
            + ''.join(
                f'<iframe srcdoc="{label.replace(chr(34), "&quot;")}" title="QR label"></iframe>'
                for label in labels
            )
            + '</div></body></html>'
        )
        response = HttpResponse(html_doc, content_type='text/html; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="smarthospital-qr-labels.html"'
        return response


class QRLookupView(APIView):
    """Validate an opaque QR token and return a permission-scoped equipment profile."""

    @require_permissions('sh:qr.scan')
    def get(self, request):
        user = get_api_user(request)
        token_value = request.query_params.get('token', '').strip()
        if not token_value:
            return Response({'detail': 'QR token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        token = EquipmentQRToken.objects.select_related('equipment', 'equipment__lieu').filter(
            token=token_value, revoked=False, equipment__archive=False
        ).first()
        if token is None:
            audit_event(user, 'qr_invalid_token', details={'token_prefix': token_value[:8]})
            return Response({'detail': 'Invalid or revoked QR token.'}, status=status.HTTP_404_NOT_FOUND)
        token.record_scan()
        audit_event(user, 'qr_scanned', 'equipment', token.equipment_id, {'token_prefix': token.token[:8]})
        return Response(build_equipment_lookup(token.equipment, user))


class QRBreakdownRequestView(APIView):
    """Submit an intervention request (breakdown report) from a scanned QR code."""

    @require_permissions('di:create')
    def post(self, request):
        user = get_api_user(request)
        token_value = str(request.data.get('token', '') or '').strip()
        if not token_value:
            return Response({'detail': 'QR token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        token = EquipmentQRToken.objects.select_related('equipment').filter(
            token=token_value, revoked=False, equipment__archive=False
        ).first()
        if token is None:
            return Response({'detail': 'Invalid or revoked QR token.'}, status=status.HTTP_404_NOT_FOUND)

        equipment = token.equipment
        statut_suppose = str(request.data.get('statut_suppose') or 'DEGRADE')
        valid_statuses = {c[0] for c in DemandeIntervention.STATUTS_EQUIPEMENT_CHOICES}
        if statut_suppose not in valid_statuses:
            return Response({'detail': 'Invalid equipment condition status.'}, status=status.HTTP_400_BAD_REQUEST)
        commentaire = str(request.data.get('commentaire') or '').strip()
        if not commentaire:
            return Response({'commentaire': ['This field is required.']}, status=status.HTTP_400_BAD_REQUEST)
        if len(commentaire) > 5000:
            return Response({'commentaire': ['Comment is too long (maximum 5000 characters).']},
                            status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        demande = DemandeIntervention.objects.create(
            nom=str(request.data.get('nom') or f"QR breakdown report: {equipment.designation}")[:255],
            commentaire=commentaire,
            statut='EN_ATTENTE',
            statut_suppose=statut_suppose,
            date_creation=now,
            date_changementStatut=now,
            utilisateur=user,
            equipement=equipment,
        )
        audit_event(
            user, 'qr_breakdown_request_created', 'demande_intervention', demande.id,
            {'equipment_id': equipment.id, 'token_prefix': token.token[:8]},
        )
        return Response(
            {
                'id': demande.id,
                'number': f"DI-{demande.id:04d}",
                'status': demande.statut,
                'equipment_id': equipment.id,
                'message': 'Breakdown request submitted successfully.',
            },
            status=status.HTTP_201_CREATED,
        )


class CalibrationDetailView(APIView):
    """Read or update the calibration record for an equipment."""

    @require_permissions('eq:viewList')
    def get(self, request, equipment_id):
        equipment = get_object_or_404(Equipement, pk=equipment_id, archive=False)
        calibration = getattr(equipment, 'calibration', None)
        if calibration is None:
            return Response({'status': 'unknown', 'equipment_id': equipment.id})
        data = EquipmentCalibrationSerializer(calibration).data
        data['equipment_id'] = equipment.id
        data['designation'] = equipment.designation
        return Response(data)

    @require_permissions('eq:edit')
    def put(self, request, equipment_id):
        return self._save(request, equipment_id)

    @require_permissions('eq:edit')
    def patch(self, request, equipment_id):
        return self._save(request, equipment_id, partial=True)

    def _save(self, request, equipment_id, partial=False):
        equipment = get_object_or_404(Equipement, pk=equipment_id, archive=False)
        calibration, _ = EquipmentCalibration.objects.get_or_create(equipment=equipment)
        data = dict(request.data)
        data.pop('equipment_id', None)
        serializer = EquipmentCalibrationSerializer(calibration, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save(updated_by=get_api_user(request))
        audit_event(get_api_user(request), 'calibration_updated', 'equipment', equipment.id,
                    {'status': calibration.status})
        out = serializer.data
        out['equipment_id'] = equipment.id
        return Response(out)


class CalibrationRemindersView(APIView):
    """Overdue and soon-due calibrations for the SmartHospital dashboard."""

    @require_permissions('eq:viewList')
    def get(self, request):
        today = timezone.localdate()
        from datetime import timedelta
        qs = EquipmentCalibration.objects.select_related('equipment', 'equipment__lieu').filter(
            equipment__archive=False, next_calibration_date__isnull=False,
            next_calibration_date__lte=today + timedelta(days=90),
        ).order_by('next_calibration_date')[:50]
        results = [
            {
                'equipment_id': c.equipment_id,
                'designation': c.equipment.designation,
                'location': c.equipment.lieu.nomLieu if c.equipment.lieu_id else None,
                'status': c.status,
                'next_calibration_date': c.next_calibration_date.isoformat(),
            }
            for c in qs
        ]
        return Response({'count': len(results), 'results': results})
