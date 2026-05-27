# MODEL.md

## Overview

This project models ESG activity ingestion as a batch-oriented review system. The database does not store calculated CO2e. It stores source activity data, parser-derived review status, normalized activity quantities, and a small audit trail for analyst actions.

The core path is:

1. A CSV file is uploaded into an `IngestionBatch`.
2. Each CSV row becomes an `EmissionRecord`.
3. Parser logic marks each record as `PENDING`, `FLAGGED`, or `FAILED`.
4. An analyst approves or flags records through PATCH endpoints.
5. Analyst actions create `AuditLog` rows.

## Client

`Client` is the tenant model.

Fields:

- `id`: Django `BigAutoField` primary key. Used as the stable tenant identifier.
- `name`: Client display name. Upload code either uses a provided `client_id` or creates/fetches a default client named `Demo Client`.
- `created_at`: Timestamp for tenant creation.

Why it exists:

The ingestion tables are designed for multiple enterprise clients. Data ownership is not inferred from uploaded file names or user accounts. It is carried directly through foreign keys.

## IngestionBatch

`IngestionBatch` represents one uploaded file and the ingestion result for that file.

Fields:

- `id`: Primary key for the batch.
- `client`: Foreign key to `Client`. This is the first multi-tenancy boundary. Every uploaded file belongs to one tenant.
- `source_type`: Choice field with `SAP`, `UTILITY`, and `TRAVEL`. This controls which parser is used and lets the UI group records by origin.
- `uploaded_at`: Auto timestamp for when the upload was received.
- `uploaded_by`: String field. The current code hardcodes this as `analyst@breatheesg.com`; there is no authentication layer.
- `status`: Choice field with `PROCESSING`, `DONE`, and `FAILED`. New batches start as `PROCESSING`. Successful parsing sets the batch to `DONE`. A file-level exception sets it to `FAILED`.
- `file_name`: Original uploaded filename.
- `row_count`: Number of `EmissionRecord` rows created from the file.
- `error_count`: Count of created records whose status is either `FLAGGED` or `FAILED`.

Why it exists:

Batch metadata is the operational control plane for ingestion. It answers: which file was uploaded, from which source, by whom, for which client, and how many rows require attention.

## EmissionRecord

`EmissionRecord` is the normalized row-level activity record. It is the main review object in the product.

Fields:

- `id`: Primary key for the row.
- `batch`: Foreign key to `IngestionBatch`. This connects each record to the uploaded file that produced it.
- `client`: Foreign key to `Client`. This duplicates the tenant relationship from the batch at record level, making tenant filtering direct and avoiding expensive joins for common record queries.
- `source_type`: Choice field with `SAP`, `UTILITY`, and `TRAVEL`. This is stored on the record even though it is also present on the batch, because review and filtering operate at row level.
- `scope`: Integer choice field with `1`, `2`, and `3`. Parser code assigns scope by source:
  - SAP rows become Scope 1.
  - Utility rows become Scope 2.
  - Travel rows become Scope 3.
- `category`: Choice field with `fuel`, `electricity`, `flight`, `hotel`, and `ground`. Parser code sets:
  - SAP to `fuel`.
  - Utility to `electricity`.
  - Travel to `flight`, `hotel`, or `ground` if recognized.
  - Unrecognized travel category is stored as an empty string and flagged.
- `activity_date`: The date used for reporting and review. SAP uses `Buchungsdatum`, utility uses `start_date`, and travel uses `travel_date`.
- `quantity`: Raw activity magnitude parsed from the source row.
- `unit`: Raw or source-facing unit. SAP stores uppercased `Mengeneinheit`; utility stores `kWh`; travel stores `km` for flights and ground, `nights` for hotels.
- `quantity_normalized`: Normalized activity magnitude. In the current implementation this is usually the same numeric value as `quantity`; there is no mass/volume/fuel-density conversion.
- `unit_normalized`: Standard unit selected by parser:
  - SAP records use `L`.
  - Utility records use `kWh`.
  - Travel flight and ground records use `km`.
  - Travel hotel records use `nights`.
- `raw_data`: JSON copy of the original CSV row. This is the source-of-truth evidence field for audit review.
- `source_row_id`: Source identifier where available:
  - SAP uses `Materialnummer`.
  - Utility uses `meter_id`.
  - Travel uses `trip_id`.
  - Fallback values are generated as `sap-row-{row_number}`, `utility-row-{row_number}`, `travel-row-{row_number}`, or `failed-row-{row_number}`.
- `status`: Review state with `PENDING`, `APPROVED`, `FLAGGED`, and `FAILED`.
- `flag_reason`: Parser or analyst reason for a flagged/failed row.
- `created_at`: Record creation timestamp.
- `updated_at`: Auto timestamp updated on every save.
- `approved_by`: Analyst identifier. Current code uses `analyst@breatheesg.com`.
- `approved_at`: Timestamp set when a record is approved.
- `is_edited`: Boolean reserved for manual edits. It defaults to `False`; no edit endpoint currently sets it.
- `edit_note`: Reserved text field for future edit explanation. It is not currently written by any endpoint.

Why it exists:

This model separates source evidence from normalized review fields. `raw_data` preserves what came in; `quantity`, `unit`, `scope`, `category`, and `status` make the row usable in an analyst workflow.

## Multi-Tenancy

Multi-tenancy is implemented through explicit `Client` foreign keys:

- `IngestionBatch.client` records which tenant owns an uploaded file.
- `EmissionRecord.client` records which tenant owns each parsed row.

The upload view accepts `client_id`. If it is not supplied, it creates or reuses `Client(name="Demo Client")`. There is no request authentication, role-based access, or tenant isolation middleware in the current code. Tenant ownership is stored in the database, but access control is not enforced.

## Scope 1/2/3 Categorization

Scope is stored in `EmissionRecord.scope` as an integer choice.

Current parser mappings:

- SAP: `scope = 1`, `category = fuel`
- Utility: `scope = 2`, `category = electricity`
- Travel: `scope = 3`, `category = flight`, `hotel`, or `ground`

This mapping is hardcoded in `backend/ingestion/parsers.py`. It is not configurable per client, facility, material, or supplier.

## Source-of-Truth Tracking

Source tracking is handled at two levels:

- Batch level: `IngestionBatch.source_type`, `file_name`, `uploaded_at`, `uploaded_by`, `row_count`, and `error_count`.
- Record level: `EmissionRecord.source_type`, `source_row_id`, `raw_data`, `created_at`, `updated_at`, `approved_by`, `approved_at`, `is_edited`, and `edit_note`.

The most important audit evidence is `raw_data`. It stores the exact dictionary produced by `csv.DictReader`, so the original column names and string values survive parser normalization.

The edit fields exist but are not active. `is_edited` remains `False` and `edit_note` remains empty unless future code writes them.

## Unit Normalization

The model keeps both source units and normalized units:

- `unit`: source-facing unit stored on the row.
- `unit_normalized`: parser-selected standard unit.
- `quantity`: parsed source quantity.
- `quantity_normalized`: normalized quantity.

Current behavior:

- SAP accepts units `L`, `KG`, and `M3`, flags anything else, stores `quantity_normalized = quantity`, and sets `unit_normalized = "L"` for all SAP rows.
- Utility stores `unit = "kWh"` and `unit_normalized = "kWh"` with the same quantity.
- Travel stores kilometers for flights and ground, and nights for hotels. Hotel records use `unit_normalized = "nights"`.

Important limitation:

There is no real conversion logic. SAP `KG` and `M3` rows are accepted but not converted into liters. The normalized unit says `L`, while the numeric value remains the raw quantity. That is acceptable for a demo ingestion workflow but not for production-grade activity accounting.

## Audit Trail

`AuditLog` stores analyst actions against records.

Fields:

- `id`: Primary key.
- `record`: Foreign key to `EmissionRecord`.
- `action`: String such as `APPROVED` or `FLAGGED`.
- `performed_by`: Analyst identifier. Current code uses `analyst@breatheesg.com`.
- `timestamp`: Auto timestamp for the audit event.
- `note`: Human-readable note. Approval uses `Record approved for audit lock.` Flagging uses the supplied reason.

What gets logged:

- `approve_record` creates an `AuditLog` with `action = "APPROVED"`.
- `flag_record` creates an `AuditLog` with `action = "FLAGGED"`.

What does not get logged:

- Initial ingestion does not create audit logs.
- Parser-generated flags do not create audit logs.
- There is no log for edits because there is no edit endpoint.

## What I would add with more time

1. Tenant-aware authorization. The database stores client ownership, but the API does not enforce tenant isolation.
2. Real unit conversion metadata. SAP `KG` and `M3` need material-specific density/conversion rules before claiming normalized liters.
3. Immutable review locking. Approved records should be protected from further mutation except through explicit reversal workflows with audit entries.
