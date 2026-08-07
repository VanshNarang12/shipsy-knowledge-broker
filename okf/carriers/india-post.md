---
type: Integration
title: India Post (CEPT)
description: India Post / Government of India CEPT booking APIs (labelled 'Asendia India Post' in code).
owner: carrier-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - seller-profile-service/src/vendorsync/vendorsync.service.ts (handleAsendiaIndiaPostVendorSync)
repos: [seller-profile-service]
tags: [carrier, india-post, cept, customs]
---

## What this is

Booking integration with India Post via the Government of India CEPT API gateway, with a token cache and retry logic.

## Where it lives in code

- `seller-profile-service/src/vendorsync/vendorsync.service.ts (handleAsendiaIndiaPostVendorSync)`

## Endpoints / hosts observed

- `https://apiservices.cept.gov.in/... (AUTHENTICATE / CREATE / DOCUMENT / UPDATE URLs)`

## Authentication (observed)

Token-based (authenticate URL yields a token, cached and refreshed with retry). Config: INDIA_POST_CONFIG.

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
