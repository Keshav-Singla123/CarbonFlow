from django.contrib import admin

from .models import AuditLog, Client, EmissionRecord, IngestionBatch


admin.site.register(Client)
admin.site.register(IngestionBatch)
admin.site.register(EmissionRecord)
admin.site.register(AuditLog)
