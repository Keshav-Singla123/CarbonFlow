from django.urls import path

from . import views


urlpatterns = [
    path("ingest/sap/", views.ingest_sap, name="ingest-sap"),
    path("ingest/utility/", views.ingest_utility, name="ingest-utility"),
    path("ingest/travel/", views.ingest_travel, name="ingest-travel"),
    path("records/", views.list_records, name="records"),
    path("records/<int:pk>/approve/", views.approve_record, name="approve-record"),
    path("records/<int:pk>/flag/", views.flag_record, name="flag-record"),
    path("batches/", views.list_batches, name="batches"),
    path("batches/<int:pk>/", views.batch_detail, name="batch-detail"),
    path("dashboard/stats/", views.dashboard_stats, name="dashboard-stats"),
]
