import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from io import StringIO

from .models import EmissionRecord


SAP_HEADERS = [
    "Werk",
    "Buchungsdatum",
    "Materialnummer",
    "Menge",
    "Mengeneinheit",
    "Kostenstelle",
    "Nettowert",
    "Waehrung",
]
UTILITY_HEADERS = [
    "start_date",
    "end_date",
    "meter_id",
    "facility_name",
    "consumption_kwh",
    "demand_kw",
    "tariff_code",
    "supplier",
]
TRAVEL_HEADERS = [
    "trip_id",
    "traveler_name",
    "travel_date",
    "origin",
    "destination",
    "category",
    "distance_km",
    "hotel_nights",
    "transport_mode",
    "cost_usd",
]


def read_csv(uploaded_file):
    text = uploaded_file.read().decode("utf-8-sig")
    return csv.DictReader(StringIO(text))


def parse_decimal(value):
    if value is None or str(value).strip() == "":
        return None
    normalized = str(value).strip().replace(",", ".")
    try:
        return Decimal(normalized)
    except InvalidOperation:
        return None


def parse_date(value, fmt="%Y-%m-%d"):
    if value is None or str(value).strip() == "":
        return None
    try:
        return datetime.strptime(str(value).strip(), fmt).date()
    except ValueError:
        return None


def status_from_reasons(reasons):
    return EmissionRecord.Status.FLAGGED if reasons else EmissionRecord.Status.PENDING


def parse_sap_rows(uploaded_file):
    records = []
    reader = read_csv(uploaded_file)
    for row_number, row in enumerate(reader, start=2):
        try:
            reasons = []
            activity_date = parse_date(row.get("Buchungsdatum"), "%Y%m%d")
            quantity = parse_decimal(row.get("Menge"))
            unit = (row.get("Mengeneinheit") or "").strip().upper()

            if activity_date is None:
                reasons.append("date can't be parsed")
            if quantity is None or quantity <= 0:
                reasons.append("quantity must be greater than 0")
            if unit not in {"L", "KG", "M3"}:
                reasons.append("unit is not L/KG/M3")

            records.append(
                {
                    "source_type": EmissionRecord.SourceType.SAP,
                    "scope": EmissionRecord.Scope.SCOPE_1,
                    "category": EmissionRecord.Category.FUEL,
                    "activity_date": activity_date,
                    "quantity": quantity,
                    # Store source units as-is, but standardize casing for comparison.
                    "unit": unit or (row.get("Mengeneinheit") or ""),
                    # KG and M3 are accepted but not converted to L.
                    # quantity_normalized stores the raw value.
                    # Real deployment needs material-specific density tables.
                    "quantity_normalized": quantity,
                    "unit_normalized": "L",
                    "raw_data": row,
                    "source_row_id": row.get("Materialnummer") or f"sap-row-{row_number}",
                    "status": status_from_reasons(reasons),
                    "flag_reason": "; ".join(reasons) if reasons else None,
                }
            )
        except Exception as exc:
            records.append(failed_record(row, row_number, EmissionRecord.SourceType.SAP, str(exc)))
    return records


def parse_utility_rows(uploaded_file):
    records = []
    reader = read_csv(uploaded_file)
    for row_number, row in enumerate(reader, start=2):
        try:
            reasons = []
            start_date = parse_date(row.get("start_date"))
            end_date = parse_date(row.get("end_date"))
            quantity = parse_decimal(row.get("consumption_kwh"))

            if quantity is None or quantity <= 0:
                reasons.append("consumption_kwh must be greater than 0")
            if start_date and end_date and (end_date - start_date).days > 45:
                reasons.append("billing period greater than 45 days")
            if not (row.get("meter_id") or "").strip():
                reasons.append("missing meter_id")

            records.append(
                {
                    "source_type": EmissionRecord.SourceType.UTILITY,
                    "scope": EmissionRecord.Scope.SCOPE_2,
                    "category": EmissionRecord.Category.ELECTRICITY,
                    "activity_date": start_date,
                    "quantity": quantity,
                    "unit": "kWh",
                    "quantity_normalized": quantity,
                    "unit_normalized": "kWh",
                    "raw_data": row,
                    "source_row_id": row.get("meter_id") or f"utility-row-{row_number}",
                    "status": status_from_reasons(reasons),
                    "flag_reason": "; ".join(reasons) if reasons else None,
                }
            )
        except Exception as exc:
            records.append(
                failed_record(row, row_number, EmissionRecord.SourceType.UTILITY, str(exc))
            )
    return records


def parse_travel_rows(uploaded_file):
    records = []
    reader = read_csv(uploaded_file)
    today = date.today()
    allowed_categories = {
        EmissionRecord.Category.FLIGHT,
        EmissionRecord.Category.HOTEL,
        EmissionRecord.Category.GROUND,
    }

    for row_number, row in enumerate(reader, start=2):
        try:
            reasons = []
            travel_date = parse_date(row.get("travel_date"))
            category = (row.get("category") or "").strip().lower()
            distance = parse_decimal(row.get("distance_km"))
            hotel_nights = parse_decimal(row.get("hotel_nights"))

            if travel_date and travel_date > today:
                reasons.append("travel_date is in the future")
            if category not in allowed_categories:
                reasons.append("category is unrecognized")

            if category == EmissionRecord.Category.HOTEL:
                quantity = hotel_nights
                unit = "nights"
                unit_normalized = "nights"
            else:
                quantity = distance
                unit = "km"
                unit_normalized = "km"

            if category == EmissionRecord.Category.FLIGHT and distance is None:
                reasons.append("distance not provided, airport codes only")

            records.append(
                {
                    "source_type": EmissionRecord.SourceType.TRAVEL,
                    "scope": EmissionRecord.Scope.SCOPE_3,
                    "category": category if category in allowed_categories else "",
                    "activity_date": travel_date,
                    "quantity": quantity,
                    "unit": unit,
                    "quantity_normalized": quantity,
                    "unit_normalized": unit_normalized,
                    "raw_data": row,
                    "source_row_id": row.get("trip_id") or f"travel-row-{row_number}",
                    "status": status_from_reasons(reasons),
                    "flag_reason": "; ".join(reasons) if reasons else None,
                }
            )
        except Exception as exc:
            records.append(
                failed_record(row, row_number, EmissionRecord.SourceType.TRAVEL, str(exc))
            )
    return records


def failed_record(row, row_number, source_type, reason):
    return {
        "source_type": source_type,
        "scope": EmissionRecord.Scope.SCOPE_1,
        "category": EmissionRecord.Category.FUEL,
        "activity_date": None,
        "quantity": None,
        "unit": "",
        "quantity_normalized": None,
        "unit_normalized": "",
        "raw_data": row or {},
        "source_row_id": f"failed-row-{row_number}",
        "status": EmissionRecord.Status.FAILED,
        "flag_reason": f"row parsing failed: {reason}",
    }
