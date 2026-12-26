"""Predictive Maintenance Intelligence API views (Stage 3)."""
from django.db.models import Max, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from smart_hospital.models import PredictionSnapshot
from smart_hospital.permissions import audit_event, get_api_user, require_permissions
from smart_hospital.services.prediction import (
    PREDICTION_MODEL_VERSION,
    DEFAULT_WINDOW_DAYS,
    monthly_trends,
    run_predictions,
)


def _serialize_snapshot(s):
    return {
        'id': s.id,
        'equipment_id': s.equipment_id,
        'designation': s.equipment.designation,
        'reference': s.equipment.reference,
        'location': s.equipment.lieu.nomLieu if s.equipment.lieu_id else None,
        'generated_at': s.generated_at.isoformat(),
        'model_version': s.model_version,
        'window_days': s.window_days,
        'risk_score': s.risk_score,
        'risk_level': s.risk_level,
        'insufficient_data': s.insufficient_data,
        'failure_count': s.failure_count,
        'work_order_count': s.work_order_count,
        'overdue_pm_count': s.overdue_pm_count,
        'estimated_monthly_workload': s.estimated_monthly_workload,
        'maintenance_cost': str(s.maintenance_cost),
        'explanation': s.explanation,
        'evidence': s.evidence,
        'acknowledged': s.acknowledged,
        'acknowledged_by': s.acknowledged_by.nomUtilisateur if s.acknowledged_by_id else None,
        'acknowledged_at': s.acknowledged_at.isoformat() if s.acknowledged_at else None,
        'acknowledgement_note': s.acknowledgement_note,
        'profile_url': f'/EquipmentDetail/{s.equipment_id}',
    }


def _latest_snapshots():
    """Return the most recent snapshot for each equipment."""
    latest = PredictionSnapshot.objects.values('equipment_id').annotate(last=Max('generated_at'))
    qs = PredictionSnapshot.objects.select_related('equipment', 'equipment__lieu', 'acknowledged_by')
    condition = Q()
    for row in latest:
        condition |= Q(equipment_id=row['equipment_id'], generated_at=row['last'])
    if not latest:
        return qs.none()
    return qs.filter(condition).order_by('-risk_score', 'equipment__designation')


class PredictionOverviewView(APIView):
    @require_permissions('sh:prediction.view')
    def get(self, request):
        snapshots = list(_latest_snapshots())
        high_risk = [
            _serialize_snapshot(s) for s in snapshots
            if s.risk_level in ('High', 'Critical')
        ]
        counts = {
            level: sum(1 for s in snapshots if s.risk_level == level)
            for level in ('Critical', 'High', 'Moderate', 'Low', 'Insufficient data')
        }
        last_generated = max((s.generated_at for s in snapshots), default=None)
        return Response({
            'model_version': PREDICTION_MODEL_VERSION,
            'prediction_date': last_generated.isoformat() if last_generated else None,
            'disclaimer': (
                'Statistical risk estimates derived from historical maintenance records; '
                'not guaranteed failure predictions or certified accuracy metrics.'
            ),
            'total_equipment': len(snapshots),
            'counts': counts,
            'insufficient_data_count': counts['Insufficient data'],
            'unacknowledged_high_risk': sum(1 for s in high_risk if not s.acknowledged),
            'high_risk_equipment': high_risk[:10],
            'estimated_total_monthly_workload': round(
                sum(float(s.estimated_monthly_workload) for s in snapshots), 2
            ),
            'trends': monthly_trends(DEFAULT_WINDOW_DAYS),
            'repeated_failures': [
                {
                    'equipment_id': s.equipment_id,
                    'designation': s.equipment.designation,
                    'failure_count': s.failure_count,
                    'work_order_count': s.work_order_count,
                    'risk_level': s.risk_level,
                    'profile_url': f'/EquipmentDetail/{s.equipment_id}',
                }
                for s in sorted(snapshots, key=lambda x: x.failure_count, reverse=True)[:10]
                if s.failure_count >= 2
            ],
        })


class PredictionEquipmentListView(APIView):
    @require_permissions('sh:prediction.view')
    def get(self, request):
        qs = _latest_snapshots()
        level = request.query_params.get('risk_level')
        if level:
            qs = qs.filter(risk_level=level)
        search = request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(equipment__designation__icontains=search)
                | Q(equipment__reference__icontains=search)
            )
        ack = request.query_params.get('acknowledged')
        if ack in ('true', 'false'):
            qs = qs.filter(acknowledged=(ack == 'true'))
        items = [_serialize_snapshot(s) for s in qs[:200]]
        return Response({'count': len(items), 'results': items})


class PredictionRunView(APIView):
    @require_permissions('sh:prediction.run')
    def post(self, request):
        user = get_api_user(request)
        try:
            window_days = int(request.data.get('window_days', DEFAULT_WINDOW_DAYS))
        except (ValueError, TypeError):
            return Response({'detail': 'Invalid window_days.'}, status=status.HTTP_400_BAD_REQUEST)
        if window_days < 30 or window_days > 730:
            return Response({'detail': 'window_days must be between 30 and 730.'},
                            status=status.HTTP_400_BAD_REQUEST)
        force = bool(request.data.get('force', False))
        result = run_predictions(window_days=window_days, force=force)
        audit_event(user, 'prediction_run', details=result)
        return Response(result)


class PredictionAcknowledgeView(APIView):
    @require_permissions('sh:prediction.ack')
    def post(self, request):
        user = get_api_user(request)
        try:
            snapshot_id = int(request.data.get('snapshot_id'))
        except (ValueError, TypeError):
            return Response({'detail': 'snapshot_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        snapshot = PredictionSnapshot.objects.filter(id=snapshot_id).first()
        if snapshot is None:
            return Response({'detail': 'Prediction snapshot not found.'}, status=status.HTTP_404_NOT_FOUND)
        snapshot.acknowledged = True
        snapshot.acknowledged_by = user
        snapshot.acknowledged_at = timezone.now()
        snapshot.acknowledgement_note = str(request.data.get('note') or '')[:1000]
        snapshot.save(update_fields=['acknowledged', 'acknowledged_by', 'acknowledged_at', 'acknowledgement_note'])
        audit_event(user, 'prediction_acknowledged', 'prediction_snapshot', snapshot.id,
                    {'equipment_id': snapshot.equipment_id, 'note': snapshot.acknowledgement_note})
        return Response(_serialize_snapshot(snapshot))


class PredictionHistoryView(APIView):
    @require_permissions('sh:prediction.view')
    def get(self, request):
        qs = PredictionSnapshot.objects.select_related(
            'equipment', 'equipment__lieu', 'acknowledged_by'
        ).order_by('-generated_at', '-id')
        eq_id = request.query_params.get('equipment_id')
        if eq_id and str(eq_id).isdigit():
            qs = qs.filter(equipment_id=int(eq_id))
        return Response({
            'count': min(qs.count(), 100),
            'results': [_serialize_snapshot(s) for s in qs[:100]],
        })
