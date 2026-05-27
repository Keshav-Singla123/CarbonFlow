from django.db import models


class Client(models.Model):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class IngestionBatch(models.Model):
    class SourceType(models.TextChoices):
        SAP = "SAP", "SAP"
        UTILITY = "UTILITY", "Utility"
        TRAVEL = "TRAVEL", "Travel"

    class Status(models.TextChoices):
        PROCESSING = "PROCESSING", "Processing"
        DONE = "DONE", "Done"
        FAILED = "FAILED", "Failed"

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="batches")
    source_type = models.CharField(max_length=20, choices=SourceType.choices)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PROCESSING
    )
    file_name = models.CharField(max_length=255)
    row_count = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.source_type} - {self.file_name}"


class EmissionRecord(models.Model):
    class SourceType(models.TextChoices):
        SAP = "SAP", "SAP"
        UTILITY = "UTILITY", "Utility"
        TRAVEL = "TRAVEL", "Travel"

    class Scope(models.IntegerChoices):
        SCOPE_1 = 1, "Scope 1"
        SCOPE_2 = 2, "Scope 2"
        SCOPE_3 = 3, "Scope 3"

    class Category(models.TextChoices):
        FUEL = "fuel", "Fuel"
        ELECTRICITY = "electricity", "Electricity"
        FLIGHT = "flight", "Flight"
        HOTEL = "hotel", "Hotel"
        GROUND = "ground", "Ground"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        FLAGGED = "FLAGGED", "Flagged"
        FAILED = "FAILED", "Failed"

    batch = models.ForeignKey(
        IngestionBatch, on_delete=models.CASCADE, related_name="records"
    )
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="records")
    source_type = models.CharField(max_length=20, choices=SourceType.choices)
    scope = models.PositiveSmallIntegerField(choices=Scope.choices)
    category = models.CharField(max_length=20, choices=Category.choices)
    activity_date = models.DateField(null=True, blank=True)
    quantity = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    quantity_normalized = models.DecimalField(
        max_digits=18, decimal_places=4, null=True, blank=True
    )
    unit_normalized = models.CharField(max_length=50, blank=True)
    raw_data = models.JSONField()
    source_row_id = models.CharField(max_length=255, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    flag_reason = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_by = models.CharField(max_length=255, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    is_edited = models.BooleanField(default=False)
    edit_note = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.source_type} {self.activity_date} {self.status}"


class AuditLog(models.Model):
    record = models.ForeignKey(
        EmissionRecord, on_delete=models.CASCADE, related_name="audit_logs"
    )
    action = models.CharField(max_length=255)
    performed_by = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)

    def __str__(self):
        return f"{self.action} by {self.performed_by}"
