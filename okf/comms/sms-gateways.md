---
type: Integration
title: SMS gateways (multi-provider)
description: A multi-provider SMS dispatcher routing to 40+ external SMS gateways.
owner: platform-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - alpha-project-raven/lib/sms-helper.js (dispatcher + smsHandlers map)
  - alpha-project-raven/common/domain-models/integration-marketplace/constant.js (provider catalog + doc URLs)
  - alpha-projectx/lib/sms-helper.js (Twilio, 24x7SMS)
repos: [alpha-project-raven, alpha-projectx, online-booking-backend]
tags: [comms, sms, multi-provider]
---

## What this is

A large SMS abstraction that routes to many external gateways via a provider map / switch. Each provider hits a distinct external API host. Documented as one concept because they share one dispatcher; split per provider if needed.

> **Note:** 40+ providers appear in the dispatcher. The list below is the subset with concrete host/handler evidence — it is not exhaustive.

## Where it lives in code

- `alpha-project-raven/lib/sms-helper.js (dispatcher + smsHandlers map)`
- `alpha-project-raven/common/domain-models/integration-marketplace/constant.js (provider catalog + doc URLs)`
- `alpha-projectx/lib/sms-helper.js (Twilio, 24x7SMS)`

## Endpoints / hosts observed

- `api.twilio.com (Twilio)`
- `alerts.kaleyra.com (Kaleyra)`
- `api.msg91.com (MSG91)`
- `api.unifonic.com (Unifonic)`
- `*.infobip.com (Infobip)`
- `api.taqnyat.sa (Taqnyat)`
- `api.connekio.com (Connekio)`
- `mshastra.com (Mobishastra)`
- `smsapi.24x7sms.com/api_2.0/SendSMS.aspx (24x7SMS)`
- `+ Exotel, Mobily, Msegat, BulkGate, SSL Wireless, SMS.to, Monty Mobile, Cequens, Vonage, SMSGlobal, Omantel, and more`

## Authentication (observed)

Per-provider (API keys / sender IDs) from org/marketplace config.

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
