"""DRF serializers for SmartHospital endpoints."""
from rest_framework import serializers

from equipement.models import Equipement
from smart_hospital.models import EquipmentCalibration, EquipmentQRToken


class EquipmentQRTokenSerializer(serializers.ModelSerializer):
    equipment_id = serializers.IntegerField(source='equipment.id', read_only=True)
    designation = serializers.CharField(source='equipment.designation', read_only=True)
    reference = serializers.CharField(source='equipment.reference', read_only=True, allow_null=True)
    location = serializers.CharField(source='equipment.lieu.nomLieu', read_only=True)
    status = serializers.SerializerMethodField()
    calibration_status = serializers.SerializerMethodField()

    class Meta:
        model = EquipmentQRToken
        fields = [
            'equipment_id', 'designation', 'reference', 'location', 'status',
            'calibration_status', 'token', 'created_at', 'scan_count', 'last_scanned_at',
        ]

    def get_status(self, obj):
        latest = obj.equipment.statuts.order_by('-dateChangement').first()
        return latest.statut if latest else None

    def get_calibration_status(self, obj):
        calibration = getattr(obj.equipment, 'calibration', None)
        return calibration.status if calibration else 'unknown'


class EquipmentCalibrationSerializer(serializers.ModelSerializer):
    equipment_id = serializers.PrimaryKeyRelatedField(
        source='equipment',
        queryset=Equipement.objects.all(),
        write_only=True,
        required=False,
    )
    status = serializers.CharField(read_only=True)

    class Meta:
        model = EquipmentCalibration
        fields = [
            'equipment_id', 'last_calibration_date', 'next_calibration_date',
            'certificate', 'notes', 'status', 'updated_at',
        ]
        read_only_fields = ['updated_at']

    def validate(self, data):
        last = data.get('last_calibration_date')
        nxt = data.get('next_calibration_date')
        if last and nxt and nxt <= last:
            raise serializers.ValidationError('Next calibration date must be after the last calibration date.')
        return data
