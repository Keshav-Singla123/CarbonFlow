from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def api_index(request):
    return Response(
        {
            "name": "Breathe ESG Ingestor API",
            "status": "ok",
            "endpoints": {
                "dashboard_stats": "/api/dashboard/stats/",
                "records": "/api/records/",
                "batches": "/api/batches/",
                "ingest_sap": "/api/ingest/sap/",
                "ingest_utility": "/api/ingest/utility/",
                "ingest_travel": "/api/ingest/travel/",
            },
            "frontend": "http://127.0.0.1:5173",
        }
    )


urlpatterns = [
    path("", api_index, name="api-index"),
    path("favicon.ico", lambda request: HttpResponse(status=204)),
    path("admin/", admin.site.urls),
    path("api/", include("ingestion.urls")),
]
