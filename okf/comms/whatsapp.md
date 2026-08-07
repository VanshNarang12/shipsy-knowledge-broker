---
type: Integration
title: WhatsApp (BSPs)
description: WhatsApp messaging via Airtel IQ, Kaleyra and Exotel business-solution providers.
owner: platform-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - alpha-project-raven/lib/whatsapp-helper.js
  - alpha-project-raven/common/domain-models/whatsapp-module/whatsapp-message-handler.js
  - alpha-project-raven/common/domain-models/ofd-whatsapp-communication/whatsapp-integration-api.js
repos: [alpha-project-raven, alpha-projectx]
tags: [comms, whatsapp, multi-provider]
---

## What this is

WhatsApp messaging routed through multiple BSPs (Airtel IQ, Kaleyra, Exotel). Includes OFD (out-for-delivery) WhatsApp notifications via a DTDC notification API.

> **Note:** In alpha-projectx the WhatsApp BSP is org-config-driven and not hardcoded in the files inspected.

## Where it lives in code

- `alpha-project-raven/lib/whatsapp-helper.js`
- `alpha-project-raven/common/domain-models/whatsapp-module/whatsapp-message-handler.js`
- `alpha-project-raven/common/domain-models/ofd-whatsapp-communication/whatsapp-integration-api.js`

## Endpoints / hosts observed

- `iqwhatsapp.airtel.in (Airtel IQ)`

## Authentication (observed)

_Not yet documented — verify against the source files above._

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
