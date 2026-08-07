---
type: API Endpoint
title: "Shopify inbound webhook HMAC verification"
description: "How Shipsy verifies authenticity of inbound Shopify webhooks, and which routes are covered."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/domain-models/external-api-access/external-api-auth.js:113-126
  - alpha-projectx/common/models/ecommerce-integration-parts/shopify-gdpr-webhooks.js:8-35
repos: [alpha-projectx, shopify-v3]
tags: [shopify, api-endpoint, webhook, hmac, security]
---

## Endpoint

Validation layer for inbound webhooks (not a single URL).

**Direction:** Validation — inbound

## Authentication

n/a

## Request payload

`authenticateExternalShopifyWebhook`: `HMAC-SHA256(rawBody)` with app-level `SHOPIFY_CONFIG.SHOPIFY_APP_SECRET_KEY`, compared to header `x-shopify-hmac-sha256`.

## Response

On mismatch throws `authenticationError('Webhook Validation Failed')`.

## Validation & errors

**Coverage (from code):**
- ✅ Attached: [order softdata](./shopify-webhook-order-softdata.md), [cancel](./shopify-webhook-cancel.md).
- ⚠ NOT attached: the three [customer-portal softdata](./shopify-webhook-customer-portal-softdata.md) routes, `check/shop`, `update/token`.
- GDPR routes self-verify with the **org-level** `shopify_app_secret`, hashing `JSON.stringify(params)` instead of the raw body. `helper.authenticationError` HTTP envelope not read (gap).

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
