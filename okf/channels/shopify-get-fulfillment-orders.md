---
type: API Endpoint
title: "Shopify get fulfillment orders"
description: "Lists the fulfillment orders for a Shopify order."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js:402-425
  - shopify-v3/web/index.js:223-232 (SDK FulfillmentOrder.all)
repos: [alpha-projectx, shopify-v3]
tags: [shopify, api-endpoint, fulfillment]
---

## Endpoint

`GET https://<store>/admin/api/<version>/orders/<id>/fulfillment_orders.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <token>`. Version = `customer_portal_shopify.api_version` (default `2023-07`).

## Request payload

None (GET). `order_id` = the Shopify order id.

## Response

projectx reads `body.fulfillment_orders[]`: `.status` (`open`/`closed`), `.line_items[].line_item_id`, `.id` (used as `name`). shopify-v3 returns the SDK result keyed by `order_id` (`fulfillmentOrderDataMap`).

## Validation & errors

projectx: `timeout: 5000`, `simple: true` (non-2xx rejects) → Sentry `SHOPIFY_CUSTOMER_INTEGRATION_FULFILLMENT_ORDER_FETCH_API`, continues with empty result. No retry.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
