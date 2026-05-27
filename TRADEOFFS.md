# TRADEOFFS.md

## 1. Authentication and Multi-User Roles

### What it is

Authentication would identify real users. Role-based access would separate operators, analysts, approvers, auditors, and administrators. Tenant-aware permissions would ensure one client cannot access another client's batches or records.

### Why it was skipped

The current code deliberately avoids login. `uploaded_by`, `approved_by`, and `AuditLog.performed_by` use a hardcoded string:

`analyst@breatheesg.com`

This keeps the prototype focused on ingestion, parsing, status transitions, and review UI. It avoids the time cost of user models, JWT/session policy, invitation flows, password reset, and tenant membership management.

### Consequence of not having it

The database records client ownership, but the API does not enforce access control. Any caller who can reach the API can list all records, approve records, flag records, and inspect `raw_data`. The audit trail identifies a placeholder analyst rather than a real accountable user.

For an ESG review platform, that is a major production gap. Audit defensibility depends on knowing who changed a record, under which role, and whether they were allowed to act for that tenant.

### How I would build it properly

I would add authentication using Django's user model plus DRF authentication. Then I would add tenant membership tables such as `ClientUser` with roles like `INGESTOR`, `REVIEWER`, `APPROVER`, and `AUDITOR`.

Every queryset would be scoped by the user's allowed `Client` records. Approval endpoints would require an approval role. Audit logs would use the authenticated user's email instead of a hardcoded string. For enterprise deployment, I would also support SSO through SAML or OIDC.

## 2. Actual CO2 Emission Factor Calculation

### What it is

Emission factor calculation would convert activity data into CO2e. Examples:

- liters of diesel to kg CO2e;
- kWh electricity to location-based or market-based emissions;
- flight distance to passenger-kilometer emissions;
- hotel nights to country-specific accommodation emissions.

### Why it was skipped

The current project is an ingestion and review layer only. The models store `quantity`, `unit`, `quantity_normalized`, and `unit_normalized`, but there are no emission factor tables, no CO2e fields, and no calculation services.

This avoids premature accounting logic. Emission factors require jurisdiction, date validity, source authority, greenhouse gas breakdown, unit compatibility, and versioned methodology. Those decisions are larger than CSV ingestion.

### Consequence of not having it

The platform cannot produce emissions totals. Dashboard stats count records by review status, not carbon output. Approved records are audit-ready activity data, not final reported emissions.

There is also a normalization risk: SAP `KG` and `M3` rows are accepted, but the current code does not convert those quantities into a physically comparable unit. That is acceptable for reviewing source activity, but not for emissions reporting.

### How I would build it properly

I would add versioned emission factor models:

- `EmissionFactorSet`
- `EmissionFactor`
- `CalculationRun`
- `CalculatedEmission`

Each factor would carry source, region, category, unit, effective dates, gas coverage, and methodology. Calculation would run after approval or as a separate controlled job. Every calculated value would point back to the exact `EmissionRecord` and factor version used.

For electricity, I would split market-based and location-based calculations. For travel, I would support distance estimation from airport pairs only as an explicit enrichment step, not silently during ingestion.

## 3. Real-Time API Connections to SAP, Concur, and Utility Portals

### What it is

Real-time API connections would pull data directly from enterprise systems instead of accepting manual CSV uploads. That would include SAP integration, travel-platform OAuth/API ingestion, and utility portal connectors.

### Why it was skipped

The codebase implements three upload endpoints and CSV parsers. There are no connector clients, background jobs, credentials, refresh tokens, webhook receivers, retry queues, or synchronization cursors.

This was skipped because live integrations are high-complexity and client-specific. They require security review, vendor documentation, sandbox credentials, field mapping workshops, monitoring, and operational ownership.

### Consequence of not having it

The system depends on humans exporting files correctly and uploading them. That creates risks:

- stale data if uploads are delayed;
- duplicate uploads if the same file is ingested twice;
- missing rows if exports are filtered incorrectly;
- inconsistent column formats if a source system changes its export template.

The current code also does not validate CSV headers before parsing. A malformed enterprise export can produce rows with missing values that become flagged records rather than a precise schema error.

### How I would build it properly

I would keep the current file ingestion path as a fallback, then add connector-specific ingestion services:

- SAP: scheduled extraction through approved APIs or generated reports, with plant/material/cost-center mapping tables.
- Concur/travel: OAuth app with incremental sync by trip or expense report timestamp.
- Utility: connector abstraction per supplier or data aggregator, with meter registry and interval/billing-period handling.

Each connector would write to the same `IngestionBatch` and `EmissionRecord` models, but would add idempotency keys, sync cursors, retry logs, and connector health metrics.
