---
type: API Endpoint
title: "Shopify register webhooks"
description: "Registers order webhook subscriptions (orders/fulfilled, cancelled, updated, create) on the store."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:513-544
  - alpha-projectx/common/models/customer-analytics-parts/customer-login.js:2207-2270
  - shopify-v3/web/index.js:44-58 (SDK api.webhooks.register on OAuth callback)
repos: [alpha-projectx, shopify-v3]
tags: [shopify, api-endpoint, webhook, registration]
---

## Endpoint

`POST https://<store>/admin/api/<version>/webhooks.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <token>` + `Content-Type: application/json`.

## Request payload

Body `{ webhook: { topic, address } }`.
- Org-level (index.js): `orders/fulfilled` → `order_fulfil_webhook_url`; `orders/cancelled` → `order_cancel_webhook_url`.
- Customer-portal (customer-login.js), `address` under `customer_portal_shopify.base_url_for_webhook`: `orders/fulfilled` → `…/upload/softdataCustomerPortal`; `orders/updated` → `…/update/softdataCustomerPortal`; `orders/create` → `…/create/softdataCustomerPortal`.
- shopify-v3 registers via the SDK (`api.webhooks.register`) — APP_UNINSTALLED + GDPR only.

## Response

Only the raw `.body` of each response is stored (`orderFulfilWebhookResponse`, etc.). No field inspection.

## Validation & errors

No status-code check. Org-level failures → Slack. Customer-portal failures → Sentry `CUSTOMER_PORTAL_SHOPIFY_WEBHOOK_ERROR` + throw `wrongInputError('Error while creating webhooks in Shopify')`. No retry.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
