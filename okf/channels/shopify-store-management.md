---
type: API Endpoint
title: "Shopify store management (check / token)"
description: "Shipsy-exposed endpoints to check a linked store and set/clear its offline token."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:444-594,653,678
repos: [alpha-projectx]
tags: [shopify, api-endpoint, store, token]
---

## Endpoint

`POST /consignment/shopify/check/shop` and `POST /consignment/shopify/update/token`.

**Direction:** Management — Shipsy-exposed

## Authentication

`check/shop`: store resolution only (no HMAC). `update/token`: **no beforeRemote at all** — reads creds from the body.

## Request payload

`check/shop`: body required; returns `{ status: 200 }` (validation is the store lookup). `update/token`: body `{ shopURL, token }`. On install (token present) it calls [get shop](./shopify-get-shop.md) and [register webhooks](./shopify-register-webhooks.md), then stores `offlineToken`; on uninstall (no token) it clears them.

## Response

Both return `{ status: 'OK' }` (or `{ status: 200 }`).

## Validation & errors

Unmapped shop → `Shop URL is not mapped to any organisation`. Whitelist via `SHOPIFY_CONFIG.WHITE_LISTED_SHOP`; whitelisted-create path hardcodes `organisationId: 'shipsyflamingo'` (and has a code-as-written null-check bug). Errors optionally Slacked to `ECOMMERCE_SLACK_WEBHOOK`.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
