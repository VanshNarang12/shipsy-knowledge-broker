---
type: API Endpoint
title: "Shopify cancel webhook"
description: "Inbound orders/cancelled webhook that cancels the matching Shipsy consignment."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:329-429,786
repos: [alpha-projectx]
tags: [shopify, api-endpoint, webhook, cancel]
---

## Endpoint

`POST /consignment/shopify/cancel` (Shipsy-exposed).

**Direction:** Inbound — Shopify → Shipsy

## Authentication

HMAC ([webhook HMAC](./shopify-webhook-hmac.md)) + store resolution by `x-shopify-shop-domain`.

## Request payload

Body = Shopify order; only `params.name` (→ `customer_reference_number`) is read.

## Response

Always HTTP 200 `{ status: 'OK', loggingParams }`. Disabled/duplicate → silent `{ status: 'OK' }`.

## Validation & errors

Consignment not found → `Consignment not found - Cannot process cancellation request!`. Cancellation runs in a READ_COMMITTED transaction (30s) with `cancelReason: 'CANCELLED_BY_CLIENT'`, `userType: 'client_external_shopify'`; rollback + FAILED log on error.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
