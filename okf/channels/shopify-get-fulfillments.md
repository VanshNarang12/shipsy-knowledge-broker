---
type: API Endpoint
title: "Shopify get fulfillments"
description: "Lists fulfillments for a fulfillment order (used to detect cancelled/closed state)."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js:188-259
repos: [alpha-projectx]
tags: [shopify, api-endpoint, fulfillment]
---

## Endpoint

`GET https://<store>/admin/api/<version>/fulfillment_orders/<id>/fulfillments.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <token>`. `timeout: 5000`, `simple: true`.

## Request payload

None (GET). Called only when `isFulfillmentOrderClosed`.

## Response

Reads `body.fulfillments[]`: `[0].status` (`cancelled`), `.name`, `.id`.

## Validation & errors

On error → Sentry `SHOPIFY_CUSTOMER_INTEGRATION_FULFILLMENT_FETCH_API`, defaults to `[]`; downstream throws `Fulfillment Not Found - <salesOrderNumber>` if empty. No retry.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
