"""SmartHospital extensions: QR tracking, calibration, AI assistant and predictions.

All models use their own tables (gimao_sh_*) and reuse existing GIMAO relations.
No existing model or database field is modified.
"""
import secrets
from datetime import timedelta

from django.db import models
from django.utils import timezone

from donnees.models import Document
from equipement.models import Equipement
from utilisateur.models import Utilisateur


def generate_qr_token():
    """Opaque, URL-safe random token (never derived from the database ID)."""
    return secrets.token_urlsafe(18)


class EquipmentQRToken(models.Model):
    """Stable, opaque QR token bound to one equipment record."""

    equipment = models.OneToOneField(
        Equipement,
        on_delete=models.CASCADE,
        related_name='qr_token',
        help_text="Equipment represented by this QR label",
    )
    token = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        default=generate_qr_token,
        help_text="Opaque random token encoded in the QR code",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    last_scanned_at = models.DateTimeField(null=True, blank=True)
    scan_count = models.PositiveIntegerField(default=0)
    revoked = models.BooleanField(default=False)

    class Meta:
        db_table = 'gimao_sh_equipment_qr_token'
        verbose_name = 'Equipment QR token'
        verbose_name_plural = 'Equipment QR tokens'

    def __str__(self):
        return f"QR {self.token[:8]}… ({self.equipment.designation})"

    def record_scan(self):
        self.scan_count += 1
        self.last_scanned_at = timezone.now()
        self.save(update_fields=['scan_count', 'last_scanned_at'])


class EquipmentCalibration(models.Model):
    """Current calibration status for biomedical equipment.

    Calibration is tracked separately from generic preventive maintenance plans
    because medical devices require explicit calibration dates and certificates.
    """

    equipment = models.OneToOneField(
        Equipement,
        on_delete=models.CASCADE,
        related_name='calibration',
        help_text="Calibrated equipment",
    )
    last_calibration_date = models.DateField(null=True, blank=True)
    next_calibration_date = models.DateField(null=True, blank=True, db_index=True)
    certificate = models.ForeignKey(
        Document,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Optional calibration certificate document",
    )
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = 'gimao_sh_equipment_calibration'
        verbose_name = 'Equipment calibration'
        verbose_name_plural = 'Equipment calibrations'

    def __str__(self):
        return f"Calibration {self.equipment.designation} ({self.status})"

    @property
    def status(self):
        if not self.next_calibration_date:
            return 'unknown'
        today = timezone.localdate()
        if self.next_calibration_date < today:
            return 'overdue'
        if self.next_calibration_date <= today + timedelta(days=30):
            return 'due_soon'
        return 'valid'


class AssistantConversation(models.Model):
    """Conversation history for the AI biomedical maintenance assistant."""

    user = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='assistant_conversations')
    title = models.CharField(max_length=200, default='New conversation')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'gimao_sh_assistant_conversation'
        verbose_name = 'Assistant conversation'
        verbose_name_plural = 'Assistant conversations'
        ordering = ['-updated_at']


class AssistantMessage(models.Model):
    """Single message in an assistant conversation, with source citations."""

    conversation = models.ForeignKey(
        AssistantConversation,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    role = models.CharField(max_length=16, choices=[('user', 'User'), ('assistant', 'Assistant')])
    content = models.TextField()
    citations = models.JSONField(default=list, blank=True)
    provider = models.CharField(max_length=64, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'gimao_sh_assistant_message'
        verbose_name = 'Assistant message'
        verbose_name_plural = 'Assistant messages'
        ordering = ['created_at']


class DocumentIndex(models.Model):
    """Cached plain-text extraction of an uploaded document for retrieval QA."""

    document = models.OneToOneField(
        Document,
        on_delete=models.CASCADE,
        related_name='smart_index',
    )
    extracted_text = models.TextField(blank=True, default='')
    chunk_count = models.PositiveIntegerField(default=0)
    indexed_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'gimao_sh_document_index'
        verbose_name = 'Document text index'
        verbose_name_plural = 'Document text indexes'


class PredictionSnapshot(models.Model):
    """Point-in-time predictive maintenance risk assessment for one equipment."""

    equipment = models.ForeignKey(
        Equipement,
        on_delete=models.CASCADE,
        related_name='prediction_snapshots',
    )
    generated_at = models.DateTimeField(auto_now_add=True, db_index=True)
    model_version = models.CharField(max_length=64)
    window_days = models.PositiveIntegerField(default=180)
    risk_score = models.FloatField(null=True, blank=True)
    risk_level = models.CharField(max_length=32)
    insufficient_data = models.BooleanField(default=False)
    failure_count = models.PositiveIntegerField(default=0)
    work_order_count = models.PositiveIntegerField(default=0)
    overdue_pm_count = models.PositiveIntegerField(default=0)
    estimated_monthly_workload = models.FloatField(default=0.0)
    maintenance_cost = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    explanation = models.JSONField(default=list, blank=True)
    evidence = models.JSONField(default=dict, blank=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acknowledged_predictions',
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    acknowledgement_note = models.TextField(blank=True, default='')

    class Meta:
        db_table = 'gimao_sh_prediction_snapshot'
        verbose_name = 'Prediction snapshot'
        verbose_name_plural = 'Prediction snapshots'
        ordering = ['-generated_at', '-risk_score']


class SmartHospitalAudit(models.Model):
    """Audit trail for SmartHospital-specific operations (QR scans, AI queries, predictions)."""

    actor = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    action = models.CharField(max_length=64, db_index=True)
    target_type = models.CharField(max_length=64, blank=True, default='')
    target_id = models.CharField(max_length=64, blank=True, default='')
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'gimao_sh_audit'
        verbose_name = 'SmartHospital audit event'
        verbose_name_plural = 'SmartHospital audit events'
        ordering = ['-created_at']
