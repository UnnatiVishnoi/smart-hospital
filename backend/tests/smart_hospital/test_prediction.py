"""Tests for Stage 3 — Predictive Maintenance Intelligence."""
from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from maintenance.models import BonTravailConsommable
from smart_hospital.api.prediction_views import (
    PredictionAcknowledgeView,
    PredictionOverviewView,
    PredictionRunView,
)
from smart_hospital.models import PredictionSnapshot, SmartHospitalAudit
from smart_hospital.services.prediction import (
    PREDICTION_MODEL_VERSION,
    calculate_equipment_risk,
    monthly_trends,
    run_predictions,
)
from stock.models import PorterSur
from tests.factories import (
    BonTravailFactory,
    ConsommableFactory,
    DemandeInterventionFactory,
    EquipementFactory,
    FabricantFactory,
    FournisseurFactory,
    UtilisateurFactory,
)


@pytest.fixture
def user():
    u = UtilisateurFactory()
    from utilisateur.models import Permission, RolePermission
    for code in ['sh:prediction.view', 'sh:prediction.run', 'sh:prediction.ack', 'eq:viewList']:
        p, _ = Permission.objects.get_or_create(nomPermission=code)
        RolePermission.objects.get_or_create(role=u.role, permission=p)
    return u


def call(view, user, method='get', data=None, **kwargs):
    req = getattr(APIRequestFactory(), method)('/api/smart-hospital/predictions/', data or {}, format='json')
    req.api_user = user
    return view.as_view()(req, **kwargs)


def make_history(equipment, user, days_ago_list):
    from equipement.models import Equipement
    Equipement.objects.filter(pk=equipment.pk).update(
        dateCreation=timezone.now() - timedelta(days=365)
    )
    equipment.refresh_from_db()
    for d in days_ago_list:
        dt = timezone.now() - timedelta(days=d)
        di = DemandeInterventionFactory(
            equipement=equipment, utilisateur=user, date_creation=dt, date_changementStatut=dt
        )
        BonTravailFactory(demande_intervention=di, date_assignation=dt, date_prevue=dt)


@pytest.mark.django_db
def test_insufficient_historical_data_is_explicit(user):
    eq = EquipementFactory()
    res = calculate_equipment_risk(eq)
    assert res['insufficient_data'] is True
    assert res['risk_score'] is None
    assert res['risk_level'] == 'Insufficient data'
    assert any('Insufficient historical data' in e for e in res['explanation'])


@pytest.mark.django_db
def test_repeated_failure_risk_and_explanations(user):
    eq = EquipementFactory()
    make_history(eq, user, [5, 12, 20, 40, 60, 100])
    res = calculate_equipment_risk(eq)
    assert res['insufficient_data'] is False
    assert res['risk_score'] is not None and res['risk_score'] > 30
    assert res['risk_level'] in ('Moderate', 'High', 'Critical')
    assert res['failure_count'] == 6
    assert any('Failure frequency' in e for e in res['explanation'])
    assert res['estimated_monthly_workload'] > 0
    assert res['evidence']['window_days'] == 180


@pytest.mark.django_db
def test_increasing_frequency_detected(user):
    eq = EquipementFactory()
    make_history(eq, user, [3, 10, 18, 90, 120])
    res = calculate_equipment_risk(eq)
    assert res['evidence']['increasing_frequency'] is True
    assert res['evidence']['frequency_trend_ratio'] >= 1.5


@pytest.mark.django_db
def test_high_cost_anomaly_and_monthly_trends(user):
    from utilisateur.models import Permission, RolePermission
    p, _ = Permission.objects.get_or_create(nomPermission='bt:viewList')
    RolePermission.objects.get_or_create(role=user.role, permission=p)

    equipments = [EquipementFactory() for _ in range(3)]
    conso = ConsommableFactory()
    fabricant = FabricantFactory()
    fournisseur = FournisseurFactory()
    for idx, eq in enumerate(equipments):
        make_history(eq, user, [10, 40])
        di = eq.demandes_intervention.first()
        bt = di.bons_travail.first()
        PorterSur.objects.create(
            consommable=conso, fournisseur=fournisseur, fabricant=fabricant,
            quantite=10, prix_unitaire=Decimal('100.00') if idx == 0 else Decimal('1.00'),
            date_reference_prix=timezone.now() - timedelta(days=idx),
        )
        BonTravailConsommable.objects.create(
            bon_travail=bt, consommable=conso, quantite_utilisee=2, estConfirme=True
        )
    expensive = calculate_equipment_risk(equipments[0], high_cost_threshold=150.0)
    assert expensive['maintenance_cost'] == 200.0
    assert expensive['evidence']['high_cost_anomaly'] is True
    assert any('anomaly threshold' in e for e in expensive['explanation'])
    trends = monthly_trends()
    assert isinstance(trends, list) and sum(t['failures'] for t in trends) == 6


@pytest.mark.django_db
def test_run_predictions_snapshots_and_cooldown(user):
    eq = EquipementFactory()
    make_history(eq, user, [5, 15, 25, 45])
    r1 = run_predictions(force=True)
    assert r1['created'] == 1
    assert r1['model_version'] == PREDICTION_MODEL_VERSION
    assert PredictionSnapshot.objects.count() == 1

    r2 = run_predictions()  # cooldown
    assert r2['created'] == 0 and r2['skipped'] == 'cooldown'
    assert PredictionSnapshot.objects.count() == 1  # history preserved


@pytest.mark.django_db
def test_prediction_permissions_and_acknowledgement(user):
    eq = EquipementFactory()
    make_history(eq, user, [5, 15, 25])
    run_predictions(force=True)
    snap = PredictionSnapshot.objects.first()

    no_perm = UtilisateurFactory()
    assert call(PredictionOverviewView, no_perm).status_code == 403
    assert call(PredictionRunView, no_perm, 'post').status_code == 403
    assert call(PredictionAcknowledgeView, no_perm, 'post', {'snapshot_id': snap.id}).status_code == 403

    overview = call(PredictionOverviewView, user)
    assert overview.status_code == 200
    assert overview.data['model_version'] == PREDICTION_MODEL_VERSION
    assert overview.data['prediction_date'] is not None
    assert 'not guaranteed' in overview.data['disclaimer']

    ack = call(PredictionAcknowledgeView, user, 'post', {
        'snapshot_id': snap.id, 'note': 'Reviewed by biomedical engineering'
    })
    assert ack.status_code == 200
    snap.refresh_from_db()
    assert snap.acknowledged is True and snap.acknowledged_by == user
    assert SmartHospitalAudit.objects.filter(action='prediction_acknowledged').exists()


@pytest.mark.django_db
def test_run_view_validates_window_days(user):
    bad = call(PredictionRunView, user, 'post', {'window_days': 5})
    assert bad.status_code == 400
