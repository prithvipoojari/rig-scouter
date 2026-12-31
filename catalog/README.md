# Market catalog contract

[market.toml](market.toml) contains configurations and dated offers.
[components.toml](components.toml) holds separately sourced retail parts.
Each file lists its sources. The [importer](../rig_scouter/catalog.py) loads
both in one transaction using the [SQL schema](../sql/catalog.sql).

## US sample and purchase terms

The December 31, 2026 sample includes two CORSAIR VENGEANCE builds, one
ORIGIN PC NEURON, two iBUYPOWER RDY builds, one CyberPowerPC, two PowerSpec
systems and one Alienware Aurora. This is a targeted sample of 32 GB desktops.
It cannot establish market-wide price or performance rankings.

- [ORIGIN PC](https://www.originpc.com/prebuilt-gaming-pc/) includes a monitor. The build ID
  `neuron-4500x-rts-9010105` identifies the first Ryzen 7 9800X3D / RTX 5080
  NEURON 4500X card in the public page markup. The second color variant
  is excluded. No value is subtracted for the monitor. The two-year warranty
  is parts replacement. The page names an RM1000x without specifying wattage.
- The three Micro Center offers require in-store pickup. Stock is unknown
  without a selected store. Use the single-unit price.
- The [RDY Y50](https://www.ibuypower.com/store/rdy-y50-r01v4) ships its graphics card uninstalled.
  An add-to-cart button alone does not establish stock. The
  [CyberPowerPC](https://www.cyberpowerpc.com/system/Prebuilt-PC-GXL-99771/) amount excludes optional checkout coupons.
  Labor-only coverage is not entered as a parts warranty.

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

## Component checks

Run the importer first, then query these views in `data/rig_scouter.duckdb`.
Neither view changes a listing or transfers an FPS result to a proposed build.
Join each source ID to `sources.source_id` to inspect the cited URL and date.

```sql
SELECT listed_cpu, candidate_cpu, motherboard, board_socket, cpu_socket,
       socket_result, board_source_id, cpu_source_id
FROM cpu_socket_checks
WHERE config_id = 'ibuypower-rdy-trace-x-rgb-b01-v1';

SELECT card, case_model, length_mm, max_gpu_length_mm, margin_mm, length_result,
       card_source_id, case_source_id
FROM gpu_length_checks
ORDER BY margin_mm;
```

- **Socket** — One row per desktop and candidate CPU, including the original
  CPU when available. Only an exact normalized motherboard name supplies a
  socket. The pilot uses AM5 and LGA1851 (Intel FCLGA1851). A chipset alone
  cannot identify the board. Matching sockets still require a CPU support
  list, compatible firmware and cooling.
- **Length** — One row per exact retail graphics card and case. Subtract card
  length from the case's published GPU limit in millimeters. The
  [338 mm MSI RTX 5080 GAMING TRIO OC](https://www.msi.com/Graphics-Card/GeForce-RTX-5080-16G-GAMING-TRIO-OC/Specification)
  exceeds the [Terra Graphite limit of 322 mm](https://www.fractal-design.com/products/cases/terra-series/terra/terra-graphite/)
  by 16 mm. The GPU family on a prebuilt listing does not identify a retail card.
- **Interpretation** — A known mismatch is `incompatible`. Missing evidence
  yields `insufficient_information`. An apparent fit, even at exactly zero
  margin, is `conditional`. Height, thickness, cable space, radiator placement,
  power and connectors still need verification. No whole-build approval is issued.

Board memory capacity is a component specification. An OEM can list a lower
system limit. Never use the board value to promise a supported RAM upgrade.
