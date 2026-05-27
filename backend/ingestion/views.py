from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import AuditLog, Client, EmissionRecord, IngestionBatch
from .parsers import parse_sap_rows, parse_travel_rows, parse_utility_rows
from .serializers import EmissionRecordSerializer, IngestionBatchSerializer


ANALYST_NAME = "analyst@breatheesg.com"

PARSERS = {
    IngestionBatch.SourceType.SAP: parse_sap_rows,
    IngestionBatch.SourceType.UTILITY: parse_utility_rows,
    IngestionBatch.SourceType.TRAVEL: parse_travel_rows,
}


def get_upload_client(request):
    client_id = request.data.get("client_id")
    if client_id:
        return Client.objects.get(id=client_id)
    client_name = request.data.get("client_name") or "Demo Client"
    client, _ = Client.objects.get_or_create(name=client_name)
    return client


def ingest_file(request, source_type):
    uploaded_file = request.FILES.get("file")
    if not uploaded_file:
        return Response({"detail": "file is required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        client = get_upload_client(request)
    except Client.DoesNotExist:
        return Response({"detail": "client_id was not found"}, status=status.HTTP_400_BAD_REQUEST)

    parser = PARSERS[source_type]
    batch = IngestionBatch.objects.create(
        client=client,
        source_type=source_type,
        uploaded_by=ANALYST_NAME,
        file_name=uploaded_file.name,
    )

    try:
        parsed_rows = parser(uploaded_file)
        with transaction.atomic():
            created_records = []
            for row in parsed_rows:
                created_records.append(
                    EmissionRecord.objects.create(batch=batch, client=client, **row)
                )

            error_count = sum(
                1
                for record in created_records
                if record.status
                in {EmissionRecord.Status.FLAGGED, EmissionRecord.Status.FAILED}
            )
            batch.row_count = len(created_records)
            batch.error_count = error_count
            batch.status = IngestionBatch.Status.DONE
            batch.save(update_fields=["row_count", "error_count", "status"])
    except Exception as exc:
        batch.status = IngestionBatch.Status.FAILED
        batch.error_count = 1
        batch.save(update_fields=["status", "error_count"])
        return Response(
            {
                "batch": IngestionBatchSerializer(batch).data,
                "detail": f"file ingestion failed: {exc}",
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {
            "batch": IngestionBatchSerializer(batch).data,
            "records": EmissionRecordSerializer(created_records[:20], many=True).data,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def ingest_sap(request):
    return ingest_file(request, IngestionBatch.SourceType.SAP)


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def ingest_utility(request):
    return ingest_file(request, IngestionBatch.SourceType.UTILITY)


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def ingest_travel(request):
    return ingest_file(request, IngestionBatch.SourceType.TRAVEL)


@api_view(["GET"])
def list_records(request):
    records = EmissionRecord.objects.select_related("batch", "client").order_by("-created_at")
    if request.query_params.get("status"):
        records = records.filter(status=request.query_params["status"])
    if request.query_params.get("source"):
        records = records.filter(source_type=request.query_params["source"])
    if request.query_params.get("source_type"):
        records = records.filter(source_type=request.query_params["source_type"])
    if request.query_params.get("scope"):
        records = records.filter(scope=request.query_params["scope"])
    if request.query_params.get("batch"):
        records = records.filter(batch_id=request.query_params["batch"])

    return Response(EmissionRecordSerializer(records, many=True).data)


@api_view(["PATCH"])
def approve_record(request, pk):
    try:
        record = EmissionRecord.objects.get(pk=pk)
    except EmissionRecord.DoesNotExist:
        return Response({"detail": "record not found"}, status=status.HTTP_404_NOT_FOUND)

    record.status = EmissionRecord.Status.APPROVED
    record.approved_by = ANALYST_NAME
    record.approved_at = timezone.now()
    record.flag_reason = None
    record.save(update_fields=["status", "approved_by", "approved_at", "flag_reason", "updated_at"])
    AuditLog.objects.create(
        record=record,
        action="APPROVED",
        performed_by=ANALYST_NAME,
        note="Record approved for audit lock.",
    )
    return Response(EmissionRecordSerializer(record).data)


@api_view(["PATCH"])
def flag_record(request, pk):
    try:
        record = EmissionRecord.objects.get(pk=pk)
    except EmissionRecord.DoesNotExist:
        return Response({"detail": "record not found"}, status=status.HTTP_404_NOT_FOUND)

    reason = request.data.get("reason") or request.data.get("flag_reason")
    if not reason:
        return Response({"detail": "reason is required"}, status=status.HTTP_400_BAD_REQUEST)

    record.status = EmissionRecord.Status.FLAGGED
    record.flag_reason = reason
    record.approved_by = None
    record.approved_at = None
    record.save(update_fields=["status", "flag_reason", "approved_by", "approved_at", "updated_at"])
    AuditLog.objects.create(
        record=record,
        action="FLAGGED",
        performed_by=ANALYST_NAME,
        note=reason,
    )
    return Response(EmissionRecordSerializer(record).data)


@api_view(["GET"])
def list_batches(request):
    batches = IngestionBatch.objects.select_related("client").order_by("-uploaded_at")
    return Response(IngestionBatchSerializer(batches, many=True).data)


@api_view(["GET"])
def batch_detail(request, pk):
    try:
        batch = IngestionBatch.objects.select_related("client").get(pk=pk)
    except IngestionBatch.DoesNotExist:
        return Response({"detail": "batch not found"}, status=status.HTTP_404_NOT_FOUND)

    records = batch.records.select_related("client", "batch").order_by("-created_at")
    counts = records.values("status").annotate(count=Count("id"))
    summary = {item["status"].lower(): item["count"] for item in counts}
    return Response(
        {
            "batch": IngestionBatchSerializer(batch).data,
            "summary": {
                "parsed": records.count(),
                "pending": summary.get("pending", 0),
                "approved": summary.get("approved", 0),
                "flagged": summary.get("flagged", 0),
                "failed": summary.get("failed", 0),
            },
            "records": EmissionRecordSerializer(records, many=True).data,
        }
    )


@api_view(["GET"])
def dashboard_stats(request):
    counts = EmissionRecord.objects.values("status").annotate(count=Count("id"))
    by_status = {item["status"]: item["count"] for item in counts}
    return Response(
        {
            "total": EmissionRecord.objects.count(),
            "pending": by_status.get(EmissionRecord.Status.PENDING, 0),
            "approved": by_status.get(EmissionRecord.Status.APPROVED, 0),
            "flagged": by_status.get(EmissionRecord.Status.FLAGGED, 0),
            "failed": by_status.get(EmissionRecord.Status.FAILED, 0),
        }
    )
