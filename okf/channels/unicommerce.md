---
type: Integration
title: Unicommerce
description: Unicommerce OMS aggregator integration.
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - alpha-projectx/common/models/unicommerce-integration-parts/unicommerce-api.js
repos: [alpha-projectx]
tags: [channel, oms, unicommerce]
---

## What this is

Order-management-system aggregator integration.

## Where it lives in code

- `alpha-projectx/common/models/unicommerce-integration-parts/unicommerce-api.js`

## Endpoints / hosts observed

_None captured during the sweep — verify against the source files above._

## Authentication (observed)

Uses UNICOMMERCE_JWT_SECRET (JWT-based).

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
