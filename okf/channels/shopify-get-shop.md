---
type: API Endpoint
title: "Shopify get shop details"
description: "Fetches store profile details (name, address, contact) on install/token update."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:485-512
repos: [alpha-projectx]
tags: [shopify, api-endpoint, shop]
---

## Endpoint

`GET https://<store>/admin/api/<version>/shop.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <token>` + `Content-Type: application/json`. Version from `SHOPIFY_CONFIG.SHOPIFY_API_VERSION`.

## Request payload

None (GET). Only runs when a `token` is present.

## Response

Reads `body.shop`: `name || shop_owner`, `email`, `province || province_code`, `country || country_code || country_name`, `address1`, `address2`, `zip`, `city`, `phone`, `latitude`, `longitude` → stored as `shopDetails`.

## Validation & errors

No per-request status check. Any error posts to Slack `SHOPIFY_CONFIG.ECOMMERCE_SLACK_WEBHOOK`. No retry.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
