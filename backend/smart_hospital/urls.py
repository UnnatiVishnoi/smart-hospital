"""SmartHospital API URLconf, mounted at /api/smart-hospital/."""
from django.urls import path

from smart_hospital.api import ai_views, prediction_views, qr_views

urlpatterns = [
    # Stage 1 — QR equipment tracking
    path('qr/', qr_views.QREquipmentListView.as_view(), name='sh-qr-list'),
    path('qr/print/', qr_views.QRPrintSheetView.as_view(), name='sh-qr-print-sheet'),
    path('qr/lookup/', qr_views.QRLookupView.as_view(), name='sh-qr-lookup'),
    path('qr/breakdown-request/', qr_views.QRBreakdownRequestView.as_view(), name='sh-qr-breakdown-request'),
    path('qr/<int:equipment_id>/', qr_views.QREquipmentDetailView.as_view(), name='sh-qr-detail'),
    path('qr/<int:equipment_id>/image/', qr_views.QRImageView.as_view(), name='sh-qr-image'),
    path('qr/<int:equipment_id>/label/', qr_views.QRLabelView.as_view(), name='sh-qr-label'),
    path('calibration/due/', qr_views.CalibrationRemindersView.as_view(), name='sh-calibration-reminders'),
    path('calibration/<int:equipment_id>/', qr_views.CalibrationDetailView.as_view(), name='sh-calibration-detail'),

    # Stage 2 — AI biomedical maintenance assistant
    path('assistant/status/', ai_views.AssistantStatusView.as_view(), name='sh-assistant-status'),
    path('assistant/conversations/', ai_views.ConversationListView.as_view(), name='sh-assistant-conversations'),
    path('assistant/conversations/<int:conversation_id>/messages/',
         ai_views.ConversationMessagesView.as_view(), name='sh-assistant-messages'),
    path('assistant/query/', ai_views.AssistantQueryView.as_view(), name='sh-assistant-query'),
    path('assistant/index-documents/', ai_views.DocumentIndexView.as_view(), name='sh-assistant-index'),

    # Stage 3 — Predictive maintenance intelligence
    path('predictions/overview/', prediction_views.PredictionOverviewView.as_view(), name='sh-prediction-overview'),
    path('predictions/equipment/', prediction_views.PredictionEquipmentListView.as_view(), name='sh-prediction-equipment'),
    path('predictions/run/', prediction_views.PredictionRunView.as_view(), name='sh-prediction-run'),
    path('predictions/acknowledge/', prediction_views.PredictionAcknowledgeView.as_view(), name='sh-prediction-ack'),
    path('predictions/history/', prediction_views.PredictionHistoryView.as_view(), name='sh-prediction-history'),
]
