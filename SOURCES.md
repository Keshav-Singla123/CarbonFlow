# SOURCES.md

## SAP

### Real-world format represented

The project represents SAP as a German flat file export. The parser expects operational/procurement-style columns rather than a live SAP API payload.

Expected columns in code:

`Werk`, `Buchungsdatum`, `Materialnummer`, `Menge`, `Mengeneinheit`, `Kostenstelle`, `Nettowert`, `Waehrung`

The code defines `SAP_HEADERS`, but it does not enforce header validation. `csv.DictReader` reads whatever is present, and the parser pulls values by these exact names.

### Actual sample file

`backend/sample_data/sap_sample.csv` contains 20 rows.

The sample includes:

- Plant codes from `DE01` through `DE10`.
- German booking dates in `YYYYMMDD` shape.
- Material numbers such as `FUEL-DIESEL-001`, `FUEL-PETROL-002`, `FUEL-GAS-003`, `PROC-CHEM-010`, `PROC-LUBE-020`, and `PROC-PACK-030`.
- Units `L`, `KG`, `M3`, and one invalid unit `ST`.
- Cost centers like `CC-100`.
- Net values and currency `EUR`.

Intentional edge cases:

- Row with `Mengeneinheit = ST`, which triggers `unit is not L/KG/M3`.
- Row with `Buchungsdatum = 20250230`, which cannot parse as a real date.
- Row with `Buchungsdatum = 20251301`, which has an invalid month.

### Parsed columns and mapping

- `Buchungsdatum` parses into `activity_date` with format `%Y%m%d`.
- `Menge` parses into `quantity`.
- `Mengeneinheit` uppercases into `unit`.
- `Materialnummer` becomes `source_row_id`.
- The full row is stored in `raw_data`.

Hardcoded normalized fields:

- `source_type = SAP`
- `scope = 1`
- `category = fuel`
- `quantity_normalized = quantity`
- `unit_normalized = L`

### Flag conditions

SAP rows are flagged when:

- `Buchungsdatum` cannot parse: `date can't be parsed`
- `Menge` is missing, non-numeric, or `<= 0`: `quantity must be greater than 0`
- `Mengeneinheit` is not `L`, `KG`, or `M3`: `unit is not L/KG/M3`

The sample is designed to exercise bad-date and bad-unit review paths.

### What would break with a real enterprise client

The parser does not validate headers before row parsing. It also does not handle localized decimal thousands separators, alternate SAP date formats, material descriptions, company codes, multiple currencies, batch numbers, reversal postings, or unit conversion by material.

The largest accounting issue is normalization. `KG` and `M3` rows are accepted, but `quantity_normalized` remains unchanged while `unit_normalized` is set to `L`. A real SAP deployment would need material master data or conversion tables before this could support audit-grade reporting.

## Utility

### Real-world format represented

The project represents electricity data as a Green Button style CSV export. It models billing periods and meter-level consumption, not interval XML or raw utility invoices.

Expected columns in code:

`start_date`, `end_date`, `meter_id`, `facility_name`, `consumption_kwh`, `demand_kw`, `tariff_code`, `supplier`

The code defines `UTILITY_HEADERS`, but does not enforce header validation.

### Actual sample file

`backend/sample_data/utility_sample.csv` contains 15 rows.

The sample includes:

- German facility names such as Berlin Plant, Munich Office, Hamburg Warehouse, Frankfurt Hub, and Dresden Plant.
- Meter IDs from `MTR-1001` through `MTR-1015`.
- Consumption values in `consumption_kwh`.
- Demand values in `demand_kw`.
- Tariff codes such as `IND-A`, `COM-B`, and `IND-C`.
- Supplier names such as Stadtwerke Berlin, Isar Energy, Hanse Power, and RuhrGrid.

Intentional edge cases:

- `MTR-1002` has billing period `2025-01-01` to `2025-02-20`, which is greater than 45 days.
- `MTR-1007` has billing period `2025-02-01` to `2025-03-22`, which is greater than 45 days.
- `MTR-1010` has `consumption_kwh = 0`.

The parser also has a missing-meter rule, but the current sample file does not include a missing `meter_id` row.

### Parsed columns and mapping

- `start_date` parses into `activity_date`.
- `end_date` is used only for billing-period anomaly detection.
- `consumption_kwh` parses into `quantity`.
- `meter_id` becomes `source_row_id`.
- The full row is stored in `raw_data`.

Hardcoded normalized fields:

- `source_type = UTILITY`
- `scope = 2`
- `category = electricity`
- `unit = kWh`
- `quantity_normalized = consumption_kwh`
- `unit_normalized = kWh`

### Flag conditions

Utility rows are flagged when:

- `consumption_kwh` is missing, non-numeric, or `<= 0`: `consumption_kwh must be greater than 0`
- Both dates parse and billing period is greater than 45 days: `billing period greater than 45 days`
- `meter_id` is empty after trimming: `missing meter_id`

The sample is designed to trigger long billing-period and zero-consumption review paths.

### What would break with a real enterprise client

Real utility data often has meter changes, multiple registers, estimated reads, billing corrections, interval data, overlapping periods, and market-based certificate data. The current parser only handles simple monthly consumption.

It also does not reject malformed date fields unless they affect the implemented rules. For example, a missing or bad `start_date` would produce a null `activity_date` but not automatically flag the row unless another rule triggers.

For production, the system would need meter registry management, duplicate billing-period detection, unit variations such as MWh, and stronger schema validation.

## Travel

### Real-world format represented

The project represents business travel as a Concur-style CSV export. It is a trip-record abstraction, not a live Concur OAuth/API integration.

Expected columns in code:

`trip_id`, `traveler_name`, `travel_date`, `origin`, `destination`, `category`, `distance_km`, `hotel_nights`, `transport_mode`, `cost_usd`

The code defines `TRAVEL_HEADERS`, but does not enforce header validation.

### Actual sample file

`backend/sample_data/travel_sample.csv` contains 20 rows.

The sample includes:

- Flight routes using airport codes such as `DEL`, `BOM`, `BLR`, `LHR`, and `JFK`.
- Hotels in Delhi, London, Bengaluru, and New York represented through `hotel_nights`.
- Ground travel between Indian cities such as Mumbai to Pune, Delhi to Gurgaon, and Chennai to Bengaluru.
- Costs in `cost_usd`.

Intentional edge cases:

- `TR-0003`, `TR-0008`, and `TR-0013` are flight rows with empty `distance_km`.

The parser also detects future travel dates and unrecognized categories, but the current sample file does not include those cases.

### Parsed columns and mapping

- `travel_date` parses into `activity_date`.
- `category` lowercases into the record category if it is `flight`, `hotel`, or `ground`.
- For `flight`, `distance_km` becomes `quantity`, `unit = km`, and `unit_normalized = km`.
- For `ground`, `distance_km` becomes `quantity`, `unit = km`, and `unit_normalized = km`.
- For `hotel`, `hotel_nights` becomes `quantity`, `unit = nights`, and `unit_normalized = nights`.
- `trip_id` becomes `source_row_id`.
- The full row is stored in `raw_data`.

Hardcoded normalized fields:

- `source_type = TRAVEL`
- `scope = 3`
- `quantity_normalized = quantity`

### Flag conditions

Travel rows are flagged when:

- `travel_date` parses and is greater than `date.today()`: `travel_date is in the future`
- `category` is not `flight`, `hotel`, or `ground`: `category is unrecognized`
- `category = flight` and `distance_km` is empty or non-numeric: `distance not provided, airport codes only`

The sample is designed to trigger the missing-flight-distance path.

### What would break with a real enterprise client

Real travel data often has multi-leg flights, airport-to-airport routing, cabin class, passenger count, refunds, cancellations, currency conversion, expense report status, and itinerary updates. The current parser treats each row as one activity event and does not enrich airport pairs into distance.

The code also does not validate hotel nights greater than zero, ground distance greater than zero, missing travel dates, or invalid transport modes. A production travel connector would need itinerary normalization, duplicate-trip detection, and explicit treatment for missing distance estimation rather than only flagging airport-code-only flights.
