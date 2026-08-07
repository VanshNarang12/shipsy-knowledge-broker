---
type: API Endpoint
title: "Shopify customer-portal softdata webhooks"
description: "Inbound orders/create|updated|fulfilled webhooks for the customer-portal (multi-store) flow."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:163-229,597-625,812-888
repos: [alpha-projectx]
tags: [shopify, api-endpoint, webhook, customer-portal]
---

## Endpoint

`POST /consignment/shopify/{upload,update,create}/softdataCustomerPortal` (Shipsy-exposed).

**Direction:** Inbound — Shopify → Shipsy

## Authentication

⚠ **Only** store resolution (`setLinkedStoreExternalShopifyCustomerApi`, `ActiveCustomerShops`). **No HMAC verification** is attached to these routes — flagged for review.

## Request payload

Body = Shopify order; `params.shop` set to `shopURL`. Mapped by `convertShopifyWebhookToShipsyForOrg` (a different mapper than the org-level one — its field mapping was not read here; mark as a gap).

## Response

Always HTTP 200 `{ status: 'OK', loggingParams }`.

## Validation & errors

`assert(organisationId)`, `assert(customerId)`. `customer not found!`; portal disabled → `{ status: 'OK' }`; missing shop URL → `Shop URL is not present in request headers`; unmapped store → `Shop URL is not mapped to any customer of organisation`; inactive store → `This store is marked inactive by customer!!!`.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
