---
type: API Endpoint
title: "Shopify products (count / create)"
description: "Counts products and creates demo products (sample/scaffold endpoints)."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - shopify-v3/web/index.js:95-114
  - shopify-v3/web/product-creator.js:72-122
repos: [shopify-v3]
tags: [shopify, api-endpoint, products, graphql]
---

## Endpoint

REST `GET /admin/api/<version>/products/count.json` (`Product.count`); GraphQL `productCreate` mutation.

**Direction:** Outbound — Shipsy → Shopify

## Authentication

SDK session; `/api/*` gated by `validateAuthenticatedSession()`.

## Request payload

`Product.count({ session })` — no params. `productCreate` variables `{ input: { title: <random>, variants: [{ price: <random> }] } }`, looped `count` times (default 5).

## Response

`Product.count` returns Shopify's `{ count }` verbatim. `productCreate` selects `product { id }` — but the response is discarded by app code.

## Validation & errors

`products/count`: no try/catch (SDK/network failure surfaces as 500). `productCreate`: rethrows GraphqlQueryError with response detail; route returns 500 `error`. GraphQL `userErrors` are NOT treated as failures (still HTTP 200).

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
