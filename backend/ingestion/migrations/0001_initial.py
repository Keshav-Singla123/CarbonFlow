# Generated for Breathe ESG Ingestor.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Client",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="IngestionBatch",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source_type", models.CharField(choices=[("SAP", "SAP"), ("UTILITY", "Utility"), ("TRAVEL", "Travel")], max_length=20)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("uploaded_by", models.CharField(max_length=255)),
                ("status", models.CharField(choices=[("PROCESSING", "Processing"), ("DONE", "Done"), ("FAILED", "Failed")], default="PROCESSING", max_length=20)),
                ("file_name", models.CharField(max_length=255)),
                ("row_count", models.PositiveIntegerField(default=0)),
                ("error_count", models.PositiveIntegerField(default=0)),
                ("client", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="batches", to="ingestion.client")),
            ],
        ),
        migrations.CreateModel(
            name="EmissionRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source_type", models.CharField(choices=[("SAP", "SAP"), ("UTILITY", "Utility"), ("TRAVEL", "Travel")], max_length=20)),
                ("scope", models.PositiveSmallIntegerField(choices=[(1, "Scope 1"), (2, "Scope 2"), (3, "Scope 3")])),
                ("category", models.CharField(choices=[("fuel", "Fuel"), ("electricity", "Electricity"), ("flight", "Flight"), ("hotel", "Hotel"), ("ground", "Ground")], max_length=20)),
                ("activity_date", models.DateField(blank=True, null=True)),
                ("quantity", models.DecimalField(blank=True, decimal_places=4, max_digits=18, null=True)),
                ("unit", models.CharField(blank=True, max_length=50)),
                ("quantity_normalized", models.DecimalField(blank=True, decimal_places=4, max_digits=18, null=True)),
                ("unit_normalized", models.CharField(blank=True, max_length=50)),
                ("raw_data", models.JSONField()),
                ("source_row_id", models.CharField(blank=True, max_length=255)),
                ("status", models.CharField(choices=[("PENDING", "Pending"), ("APPROVED", "Approved"), ("FLAGGED", "Flagged"), ("FAILED", "Failed")], default="PENDING", max_length=20)),
                ("flag_reason", models.TextField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("approved_by", models.CharField(blank=True, max_length=255, null=True)),
                ("approved_at", models.DateTimeField(blank=True, null=True)),
                ("is_edited", models.BooleanField(default=False)),
                ("edit_note", models.TextField(blank=True, null=True)),
                ("batch", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="records", to="ingestion.ingestionbatch")),
                ("client", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="records", to="ingestion.client")),
            ],
        ),
        migrations.CreateModel(
            name="AuditLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("action", models.CharField(max_length=255)),
                ("performed_by", models.CharField(max_length=255)),
                ("timestamp", models.DateTimeField(auto_now_add=True)),
                ("note", models.TextField(blank=True)),
                ("record", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="audit_logs", to="ingestion.emissionrecord")),
            ],
        ),
    ]
