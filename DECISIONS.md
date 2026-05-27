# DECISIONS.md

## 1. Why Flat File CSV Upload Instead of Live SAP API Connection

The code implements file upload endpoints:

- `POST /api/ingest/sap/`
- `POST /api/ingest/utility/`
- `POST /api/ingest/travel/`

Each endpoint accepts a multipart CSV file and passes it to a parser function. There is no SAP connector, credential store, background sync process, or API polling job.

This was the pragmatic decision for the current build. Enterprise SAP access is usually gated by Basis teams, VPNs, service accounts, field mapping approvals, and change windows. CSV upload lets the ingestion and review logic be built without coupling the product to one customer's SAP module layout or API availability.

In this codebase, SAP rows are expected to be a German flat file with:

`Werk`, `Buchungsdatum`, `Materialnummer`, `Menge`, `Mengeneinheit`, `Kostenstelle`, `Nettowert`, `Waehrung`

The parser uses those columns directly and stores the original row in `raw_data`.

## 2. Why Green Button Format for Utility Data

The utility parser expects a Green Button style billing/export shape:

`start_date`, `end_date`, `meter_id`, `facility_name`, `consumption_kwh`, `demand_kw`, `tariff_code`, `supplier`

The decision in the code is to treat electricity as a meter/billing-period dataset rather than a generic invoice dataset. That matters because the parser can validate `meter_id`, compute billing-period length from `start_date` and `end_date`, and store electricity activity in `kWh`.

The current implementation is intentionally narrow: it does not parse XML Green Button payloads, interval reads, time zones, multiple registers, or demand charge line items. It models the utility source as CSV activity records ready for analyst review.

## 3. Why Concur-Style CSV for Travel Instead of OAuth API

The travel parser expects a Concur-style trip export:

`trip_id`, `traveler_name`, `travel_date`, `origin`, `destination`, `category`, `distance_km`, `hotel_nights`, `transport_mode`, `cost_usd`

The code chooses CSV upload rather than OAuth integration. That keeps the product focused on validating travel activity data:

- flights use distance in kilometers;
- hotels use nights;
- ground travel uses distance in kilometers.

There is no OAuth flow, token refresh, traveler identity mapping, itinerary enrichment, airport-distance lookup, or Concur expense API client. The parser assumes the exported file already contains the fields needed for review.

## 4. How Suspicious or Flagged Rows Are Detected

Flagging is implemented in `backend/ingestion/parsers.py`. A record is `FLAGGED` when the parser accumulates one or more reason strings. A record is `PENDING` when there are no reasons.

SAP flag rules:

- `Buchungsdatum` must parse with format `%Y%m%d`; otherwise reason is `date can't be parsed`.
- `Menge` must parse as a decimal and be greater than zero; otherwise reason is `quantity must be greater than 0`.
- `Mengeneinheit` must be one of `L`, `KG`, or `M3`; otherwise reason is `unit is not L/KG/M3`.

Utility flag rules:

- `consumption_kwh` must parse as a decimal and be greater than zero; otherwise reason is `consumption_kwh must be greater than 0`.
- If both `start_date` and `end_date` parse, the billing period must not exceed 45 days; otherwise reason is `billing period greater than 45 days`.
- `meter_id` must be present after trimming; otherwise reason is `missing meter_id`.

Travel flag rules:

- If `travel_date` parses and is later than `date.today()`, reason is `travel_date is in the future`.
- `category` must be one of `flight`, `hotel`, or `ground`; otherwise reason is `category is unrecognized`.
- For `flight`, `distance_km` must be present and parseable; otherwise reason is `distance not provided, airport codes only`.

Parser exceptions create `FAILED` records through `failed_record()`. That helper stores `status = FAILED` and a reason like `row parsing failed: ...`. In normal invalid-data cases, the code prefers `FLAGGED` over crashing ingestion.

## 5. How Unit Normalization Works

The project stores raw and normalized unit fields separately:

- `unit`
- `quantity`
- `unit_normalized`
- `quantity_normalized`

Actual behavior by source:

- SAP:
  - `unit` is uppercased from `Mengeneinheit`.
  - Accepted units are `L`, `KG`, and `M3`.
  - `quantity_normalized = quantity`.
  - `unit_normalized = "L"` for every SAP row.
- Utility:
  - `unit = "kWh"`.
  - `unit_normalized = "kWh"`.
  - `quantity_normalized = consumption_kwh`.
- Travel:
  - Flight and ground records use `unit = "km"` and `unit_normalized = "km"`.
  - Hotel records use `unit = "nights"` and `unit_normalized = "nights"`.

There is no actual physical conversion engine. SAP `KG` and `M3` rows are accepted but not converted into liters. That is an implementation limitation, not a complete ESG data normalization system.

## 6. Why Billing Period Anomaly Threshold Is What It Is

The exact implemented threshold is `> 45 days`.

The parser computes:

```python
(end_date - start_date).days > 45
```

If true, the row is flagged with `billing period greater than 45 days`.

This threshold fits the shape of monthly utility billing. A 30 or 31 day bill is normal; a period above 45 days is long enough to catch combined bills, missed meter reads, backbilling, or portal export aggregation without flagging every slightly delayed billing cycle.

The threshold is hardcoded. It is not configurable per utility, tariff, facility, or country.

## 7. What Scope Each Source Maps To and Why

Scope mapping is hardcoded in parser functions:

- SAP maps to `scope = 1`. The code treats SAP fuel/procurement activity as direct operational activity and stores `category = fuel`.
- Utility maps to `scope = 2`. The code treats purchased electricity consumption as indirect energy activity and stores `category = electricity`.
- Travel maps to `scope = 3`. The code treats flights, hotels, and ground travel as business travel value-chain activity and stores `category` from the travel CSV.

The mapping is source-level, not row-level. There is no material master lookup, facility ownership logic, leased-asset treatment, market-based/location-based electricity split, or spend-based fallback.

## What I Would Ask the PM

1. For SAP, do we really want every accepted `KG` and `M3` material normalized as liters, or do we need material-specific density and energy-content rules before review?
2. Should parser-generated `FLAGGED` rows be approvable as-is, or should approval require an edit note or override reason for audit defensibility?
3. Is tenant isolation required in the first production release, or is this still a single-analyst internal tool with trusted data access?
