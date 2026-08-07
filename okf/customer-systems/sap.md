---
type: Integration
title: SAP (outbound update)
description: Outbound update integration to a customer SAP system.
owner: solutions-engineering
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - alpha-projectx/server/application-config.js (SAPIntegrationUpdateEndpoint, SAPAuthUsername, SAPAuthPassword, saPickup_* fields)
repos: [alpha-projectx]
tags: [erp, sap, customer-system]
---

## What this is

Outbound update integration pushing data to a customer SAP endpoint, plus SAP pickup master-data fields. Org/client-specific.

> **Note:** This is a customer ERP integration pattern — keep it about the pattern, not a named customer.

## Where it lives in code

- `alpha-projectx/server/application-config.js (SAPIntegrationUpdateEndpoint, SAPAuthUsername, SAPAuthPassword, saPickup_* fields)`

## Endpoints / hosts observed

- `<SAPIntegrationUpdateEndpoint> (configured)`

## Authentication (observed)

Basic auth (SAPAuthUsername / SAPAuthPassword).

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
