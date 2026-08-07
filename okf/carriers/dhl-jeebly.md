---
type: Integration
title: DHL (via Jeebly Ship)
description: DHL shipment data consumed via the 'Jeebly Ship' customer integration.
owner: carrier-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - alpha-projectx/common/domain-models/consignment-handler/consignment-data-fetch/customer-integration/jeebly-dhl.js
  - alpha-projectx/common/models/dhl-shipment-collection-log.js
repos: [alpha-projectx]
tags: [carrier, dhl, jeebly]
---

## What this is

Parses DHL shipment data (BPIShipmentQueryResponse format) through a 'Jeebly Ship' customer integration; maintains a DHL collection log.

## Where it lives in code

- `alpha-projectx/common/domain-models/consignment-handler/consignment-data-fetch/customer-integration/jeebly-dhl.js`
- `alpha-projectx/common/models/dhl-shipment-collection-log.js`

## Endpoints / hosts observed

_None captured during the sweep — verify against the source files above._

## Authentication (observed)

_Not yet documented — verify against the source files above._

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
