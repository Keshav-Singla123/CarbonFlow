from rest_framework import serializers

from .models import AuditLog, Client, EmissionRecord, IngestionBatch


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ["id", "name", "created_at"]


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ["id", "record", "action", "performed_by", "timestamp", "note"]


class EmissionRecordSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.name", read_only=True)
    batch_file_name = serializers.CharField(source="batch.file_name", read_only=True)

    class Meta:
        model = EmissionRecord
        fields = [
            "id",
            "batch",
            "batch_file_name",
            "client",
            "client_name",
            "source_type",
            "scope",
            "category",
            "activity_date",
            "quantity",
            "unit",
            "quantity_normalized",
            "unit_normalized",
            "raw_data",
            "source_row_id",
            "status",
            "flag_reason",
            "created_at",
            "updated_at",
            "approved_by",
            "approved_at",
            "is_edited",
            "edit_note",
        ]
        read_only_fields = fields


class IngestionBatchSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="client.name", read_only=True)

    class Meta:
        model = IngestionBatch
        fields = [
            "id",
            "client",
            "client_name",
            "source_type",
            "uploaded_at",
            "uploaded_by",
            "status",
            "file_name",
            "row_count",
            "error_count",
        ]
        read_only_fields = fields
