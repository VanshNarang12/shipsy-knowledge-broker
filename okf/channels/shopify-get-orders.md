---
type: API Endpoint
title: "Shopify get order details"
description: "Fetches orders by id and enriches each with the national_address_code metafield."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - shopify-v3/web/index.js:160-243 (Order.all + orderMetafields)
repos: [shopify-v3]
tags: [shopify, api-endpoint, orders, graphql]
---

## Endpoint

REST `GET /admin/api/<version>/orders.json?ids=…[&fields=…]` (SDK `Order.all`) + GraphQL `orderMetafields`.

**Direction:** Outbound — Shipsy → Shopify

## Authentication

SDK session (`res.locals.shopify.session`); `/api/*` gated by `validateAuthenticatedSession()`.

## Request payload

Body: `{ orderIds[], fetchFulfilmentOrder=false, fields=[] }`. `Order.all({ ids, [fields] })`. GraphQL `orderMetafields(ids, namespace='custom', key='national_address_code')`.

## Response

Returns `{ success, orderDetails: { orderDataFromShopify, [fulfillmentOrderDataMap] }, error }`. Each order gets `national_address_code` from the metafield map (empty string if missing).

## Validation & errors

Outer try/catch → HTTP 500 `error: { message, reason }`. The metafield fetch is best-effort — a failure is logged (`metafield fetch failed`) and swallowed (map stays `{}`), it does NOT fail the request.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
