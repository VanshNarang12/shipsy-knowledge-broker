---
type: API Endpoint
title: "Shopify GDPR webhooks"
description: "The three mandatory GDPR webhooks: customers/data_request, customers/redact, shop/redact."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - shopify-v3/web/gdpr.js:1-83
  - alpha-projectx/common/models/ecommerce-integration-parts/shopify-gdpr-webhooks.js:8-135
repos: [shopify-v3, alpha-projectx]
tags: [shopify, api-endpoint, webhook, gdpr, compliance]
---

## Endpoint

`POST /customers/data_request`, `POST /customers/redact`, `POST /shop/redact`.

**Direction:** Inbound — Shopify → Shipsy

## Authentication

shopify-v3: HMAC by the SDK (`processWebhooks`), handlers do nothing else. projectx: self-verifies in `_verifyWebhookAndCreateObject` using the **org-level** `shopify_app_secret`, hashing `JSON.stringify(params)` (NOT the raw body — differs from the order webhooks).

## Request payload

Body = Shopify GDPR payload. Documented shapes: data_request `{ shop_id, shop_domain, orders_requested[], customer{ id, email, phone }, data_request{ id } }`; redact `{ shop_id, shop_domain, customer{…}, orders_to_redact[] }`; shop_redact `{ shop_id, shop_domain }`.

## Response

Returns `{ status: 'OK' }`.

## Validation & errors

⚠ shopify-v3 handlers `JSON.parse` the body and **do nothing** — mandatory webhooks are acknowledged but perform NO redaction/export. projectx persists each request to `ShopifyGdprRequests`, Slacks `SHOPIFY_GDPR_SLACK_HOOK`, and throws `HASH_DIGEST_MISMATCH` on HMAC mismatch.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
