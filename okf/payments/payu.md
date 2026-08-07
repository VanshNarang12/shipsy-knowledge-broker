---
type: Integration
title: PayU (PayUMoney)
description: PayU / PayUMoney payment gateway with webhook notifications.
owner: payments-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - online-booking-backend/app/api/payment-gateways/payUMoney/payUMoneyNotifications.js
  - alpha-project-raven/common/domain-models/payment-module/payment-gateway/payu/
repos: [online-booking-backend, alpha-projectx, alpha-project-raven]
tags: [payment, payu, webhook]
---

## What this is

PayU / PayUMoney payment gateway, including a notifications webhook handler and a response processor.

## Where it lives in code

- `online-booking-backend/app/api/payment-gateways/payUMoney/payUMoneyNotifications.js`
- `alpha-project-raven/common/domain-models/payment-module/payment-gateway/payu/`

## Endpoints / hosts observed

- `https://secure.payu.in`
- `https://test.payu.in`

## Authentication (observed)

_Not yet documented — verify against the source files above._

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
