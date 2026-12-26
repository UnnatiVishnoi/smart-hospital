"""Interpretable statistical predictive maintenance intelligence (Stage 3).

This module computes transparent risk scores from historical GIMAO records only.
It does not fabricate training data or claim prediction accuracy, and it never
modifies core work-order operations. Results are labelled as risk estimates,
not guaranteed failure predictions.
"""
import statistics
from datetime import timedelta

from django.utils import timezone

from equipement.models import Equipement, StatutEquipement
from maintenance.models import BonTravail, BonTravailConsommable, DemandeIntervention
from smart_hospital.models import PredictionSnapshot
from smart_hospital.services.qr import get_upcoming_maintenance
from stock.models import PorterSur

PREDICTION_MODEL_VERSION = 'statistical-risk-v1.0'
DEFAULT_WINDOW_DAYS = 180
MIN_HISTORY_EVENTS = 3
MIN_EQUIPMENT_AGE_DAYS = 90
RUN_COOLDOWN_MINUTES = 10

STATUS_WEIGHTS = {
    'HORS_SERVICE': 15,
    'A_LARRET': 12,
    'DEGRADE': 7,
    'EN_FONCTIONNEMENT': 0,
}


def _round(value, digits=2):
    return round(float(value), digits)


def _costs_by_equipment(bt_qs):
    """Confirmed consumable costs from work orders using latest recorded unit prices."""
    costs = {}
    lines = BonTravailConsommable.objects.filter(
        bon_travail__in=bt_qs, estConfirme=True
    ).select_related('consommable', 'bon_travail__demande_intervention')
    price_cache = {}
    for line in lines:
        eq_id = line.bon_travail.demande_intervention.equipement_id
        if line.consommable_id not in price_cache:
            price_cache[line.consommable_id] = (
                PorterSur.objects.filter(consommable_id=line.consommable_id)
                .order_by('-date_reference_prix')
                .values_list('prix_unitaire', flat=True)
                .first()
            )
        price = price_cache[line.consommable_id]
        if price is not None:
            costs[eq_id] = costs.get(eq_id, 0.0) + float(price) * line.quantite_utilisee
    return {k: _round(v) for k, v in costs.items()}


def _risk_level(score):
    if score is None:
        return 'Insufficient data'
    if score >= 80:
        return 'Critical'
    if score >= 60:
        return 'High'
    if score >= 30:
        return 'Moderate'
    return 'Low'


def calculate_equipment_risk(equipment, now=None, window_days=DEFAULT_WINDOW_DAYS,
                             high_cost_threshold=None):
    """Compute one interpretable risk assessment for an equipment."""
    now = now or timezone.now()
    cutoff = now - timedelta(days=window_days)
    month_ago = now - timedelta(days=30)

    all_di = DemandeIntervention.objects.filter(equipement=equipment, archive=False)
    all_bt = BonTravail.objects.filter(demande_intervention__equipement=equipment, archive=False)
    total_events = all_di.count() + all_bt.count()

    dis = list(all_di.filter(date_creation__gte=cutoff).values_list('date_creation', flat=True))
    bts = list(
        all_bt.filter(demande_intervention__date_creation__gte=cutoff)
        .select_related('demande_intervention')
        .values_list('demande_intervention__date_creation', flat=True)
    )
    recent_dis = sum(1 for dt in dis if dt >= month_ago)
    prior_dis = len(dis) - recent_dis
    prior_months = max(1.0, (window_days - 30) / 30.4)
    recent_rate = float(recent_dis)
    prior_rate = prior_dis / prior_months
    if prior_rate > 0:
        trend_ratio = recent_rate / prior_rate
    else:
        trend_ratio = 1.5 if recent_dis >= 2 else 1.0
    increasing = trend_ratio >= 1.5 and recent_dis >= 2

    latest_status = (
        StatutEquipement.objects.filter(equipement=equipment).order_by('-dateChangement').first()
    )
    status = latest_status.statut if latest_status else 'UNKNOWN'
    status_points = STATUS_WEIGHTS.get(status, 0)

    overdue_pm = [pm for pm in get_upcoming_maintenance(equipment) if pm['is_overdue']]
    pm_points = min(20, len(overdue_pm) * 10)
    freq_points = min(30, len(dis) * 6)
    trend_points = 20 if increasing else min(10, max(0, _round((trend_ratio - 1) * 10)))

    bt_window_qs = all_bt.filter(demande_intervention__date_creation__gte=cutoff)
    cost = _round(sum(_costs_by_equipment(bt_window_qs).values()))
    high_cost = bool(high_cost_threshold is not None and cost > high_cost_threshold)
    cost_points = 15 if high_cost else 0

    age_days = (now - equipment.dateCreation).days if equipment.dateCreation else 0
    insufficient = total_events < MIN_HISTORY_EVENTS or age_days < MIN_EQUIPMENT_AGE_DAYS

    evidence = {
        'window_days': window_days,
        'window_start': cutoff.date().isoformat(),
        'total_historical_events': total_events,
        'intervention_requests_in_window': len(dis),
        'work_orders_in_window': len(bts),
        'intervention_requests_last_30d': recent_dis,
        'intervention_requests_prior_window': prior_dis,
        'frequency_trend_ratio': _round(trend_ratio),
        'increasing_frequency': increasing,
        'overdue_preventive_maintenance': len(overdue_pm),
        'equipment_status': status,
        'confirmed_consumable_cost': cost,
        'high_cost_anomaly': high_cost,
        'equipment_age_days': age_days,
        'observation_months': _round(window_days / 30.4),
    }

    if insufficient:
        explanation = [
            f"Insufficient historical data: {total_events} recorded event(s) across all time "
            f"(minimum {MIN_HISTORY_EVENTS}) and {age_days} day(s) since registration "
            f"(minimum {MIN_EQUIPMENT_AGE_DAYS}). No numerical risk score is produced."
        ]
        score = None
    else:
        score = min(100, freq_points + trend_points + pm_points + status_points + cost_points)
        explanation = [
            f"Failure frequency: {len(dis)} intervention request(s) in {window_days} days → {freq_points}/30 points.",
            f"Frequency trend: {recent_dis} in last 30 days vs {prior_dis} in prior window "
            f"(ratio {_round(trend_ratio)}) → {trend_points}/20 points.",
            f"Overdue preventive maintenance: {len(overdue_pm)} → {pm_points}/20 points.",
            f"Current equipment status '{status}' → {status_points}/15 points.",
            f"Confirmed consumable cost {cost:,.2f}"
            + (" (above anomaly threshold)" if high_cost else " (within normal range)")
            + f" → {cost_points}/15 points.",
            "This is a statistical risk estimate based on historical records, not a guaranteed failure prediction.",
        ]

    workload = _round(len(bts) / (window_days / 30.4)) if not insufficient else 0.0
    return {
        'risk_score': score,
        'risk_level': _risk_level(score),
        'insufficient_data': insufficient,
        'failure_count': len(dis),
        'work_order_count': len(bts),
        'overdue_pm_count': len(overdue_pm),
        'estimated_monthly_workload': workload,
        'maintenance_cost': cost,
        'explanation': explanation,
        'evidence': evidence,
    }


def monthly_trends(window_days=DEFAULT_WINDOW_DAYS):
    """Monthly historical failure counts and confirmed consumable costs for charts."""
    now = timezone.now()
    cutoff = now - timedelta(days=window_days)
    dis = DemandeIntervention.objects.filter(archive=False, date_creation__gte=cutoff)
    bts = BonTravail.objects.filter(archive=False, demande_intervention__date_creation__gte=cutoff)
    buckets = {}
    for dt in dis.values_list('date_creation', flat=True):
        key = dt.strftime('%Y-%m')
        buckets.setdefault(key, {'month': key, 'failures': 0, 'work_orders': 0, 'cost': 0.0})
        buckets[key]['failures'] += 1
    for dt in bts.values_list('demande_intervention__date_creation', flat=True):
        key = dt.strftime('%Y-%m')
        buckets.setdefault(key, {'month': key, 'failures': 0, 'work_orders': 0, 'cost': 0.0})
        buckets[key]['work_orders'] += 1

    # Confirmed consumable cost per month
    lines = BonTravailConsommable.objects.filter(
        bon_travail__in=bts, estConfirme=True
    ).select_related('bon_travail__demande_intervention', 'consommable')
    price_cache = {}
    for line in lines:
        if line.consommable_id not in price_cache:
            price_cache[line.consommable_id] = (
                PorterSur.objects.filter(consommable_id=line.consommable_id)
                .order_by('-date_reference_prix')
                .values_list('prix_unitaire', flat=True)
                .first()
            )
        price = price_cache[line.consommable_id]
        if price is not None:
            key = line.bon_travail.demande_intervention.date_creation.strftime('%Y-%m')
            buckets.setdefault(key, {'month': key, 'failures': 0, 'work_orders': 0, 'cost': 0.0})
            buckets[key]['cost'] = _round(buckets[key]['cost'] + float(price) * line.quantite_utilisee)

    return [
        {**b, 'cost': _round(b['cost'])}
        for _, b in sorted(buckets.items())
    ]


def get_high_cost_threshold(window_days=DEFAULT_WINDOW_DAYS):
    """Mean + 1.5*std of positive equipment costs, or None when fewer than 3 samples."""
    cutoff = timezone.now() - timedelta(days=window_days)
    bts = BonTravail.objects.filter(archive=False, demande_intervention__date_creation__gte=cutoff)
    costs = [v for v in _costs_by_equipment(bts).values() if v > 0]
    if len(costs) < 3:
        return None
    mean = statistics.mean(costs)
    std = statistics.pstdev(costs)
    return _round(mean + 1.5 * std)


def run_predictions(window_days=DEFAULT_WINDOW_DAYS, force=False):
    """Create a new snapshot for every active equipment (prediction history is preserved)."""
    now = timezone.now()
    last = PredictionSnapshot.objects.order_by('-generated_at').first()
    if last and not force and (now - last.generated_at) < timedelta(minutes=RUN_COOLDOWN_MINUTES):
        return {
            'created': 0,
            'skipped': 'cooldown',
            'last_run': last.generated_at.isoformat(),
            'model_version': PREDICTION_MODEL_VERSION,
        }

    threshold = get_high_cost_threshold(window_days)
    equipments = list(Equipement.objects.filter(archive=False).order_by('id'))
    snapshots = []
    for eq in equipments:
        result = calculate_equipment_risk(eq, now=now, window_days=window_days,
                                          high_cost_threshold=threshold)
        snapshots.append(PredictionSnapshot(
            equipment=eq,
            model_version=PREDICTION_MODEL_VERSION,
            window_days=window_days,
            **result,
        ))
    created = PredictionSnapshot.objects.bulk_create(snapshots)
    return {
        'created': len(created),
        'skipped': None,
        'generated_at': now.isoformat(),
        'model_version': PREDICTION_MODEL_VERSION,
        'window_days': window_days,
        'insufficient_data_count': sum(1 for s in created if s.insufficient_data),
        'high_risk_count': sum(1 for s in created if s.risk_level in ('High', 'Critical')),
    }
