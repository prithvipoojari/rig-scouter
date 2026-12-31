# Market catalog contract

[market.toml](market.toml) contains the source register, configurations and dated
offers. The [SQL schema](../sql/catalog.sql) enforces keys and units. The
[importer](../rig_scouter/catalog.py) binds input values as parameters.

## Record a listing

1. Open the exact product page. Add a `[[sources]]` entry with a stable
   `source_id`, publisher, canonical public HTTPS URL and unquoted UTC access
   date (`YYYY-MM-DD`). Reuse the entry for the same URL and day. Use a new
   source ID on the next day. Remove tracking parameters and fragments. Verify
   that the clean link still identifies the product before including it.
2. Reuse the `config_id` for an unchanged build. For new builds, record
   manufacturer, lineup, model, exact SKU or vendor build code, system type,
   CPU, GPU, RAM and storage. Preserve leading zeros and laptop GPU suffixes.
   Link the specifications through `spec_source_id`. A changed build under the
   same SKU gets a new ID and a higher internal revision starting from 1.
   Keep model-only or ambiguous listings out until verified.
3. Add an `[[offers]]` entry referencing the dated source and configuration.
   One row covers one seller, market, currency and set of purchase terms for
   that configuration on that page that day. Use consistent, case-sensitive
   identifiers and terms. Separate standalone, membership and bundle offers.
   Record the displayed price before checkout and any explicit regular price.
   A stock status describes the capture date only.
4. Run the tests and importer from the [project root](../README.md#local-setup).
   Inspect the history before committing the TOML changes. Never commit a
   database, personal identifier, session URL or raw page.

## Units and missing data

- Use advertised GB for RAM and storage (1 TB = 1,000 GB), watts for PSU
  capacity and months for warranty. Omit unknown optional fields to store SQL
  NULL. Zero warranty months means explicitly no coverage.
- Record positive integer hundredths of the currency unit. The pilot supports
  USD, CAD, GBP and EUR. Keep markets and currencies separate. Use two uppercase
  letters for the country. No exchange rates or checkout costs are inferred.
- `price_cents` is the advertised payable amount for the stated terms.
  `regular_price_cents` is optional and cannot be lower. The listed amount
  is a sale price only when a higher regular price is documented.
- Missing stock information uses `unknown`. Other values are `in_stock`,
  `out_of_stock` and `preorder`. Never infer availability from a price.

## Review the history

Run this query in DuckDB against the local database. The capture date comes
from the offer page even when the specification sheet was accessed earlier.

```sql
SELECT captured_on, sku, revision, seller, market, currency, terms,
       price_cents, regular_price_cents, stock, offer_url
FROM offer_history
ORDER BY captured_on DESC, sku, seller;
```

Exact repeats are skipped. A disagreement under the same key aborts the entire
batch, including any new sources. Check the cited page and the Git diff before
retrying. This daily pilot cannot represent two prices under identical terms
on the same page on one day. Do not invent a new key to bypass a conflict.
The loader is append-only. Removing a TOML row will not erase a stored record.
Review corrections in Git and rebuild into a fresh database, preserving the
old file for comparison.
