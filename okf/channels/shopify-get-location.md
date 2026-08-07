---
type: API Endpoint
title: "Shopify get location"
description: "Fetches an origin location's address for a fulfillment."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js:599-625
repos: [alpha-projectx]
tags: [shopify, api-endpoint, location]
---

## Endpoint

`GET https://<store>/admin/api/<version>/locations/<id>.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <token>`. `timeout: 5000`, `simple: true`.

## Request payload

None (GET). Requires `originLocationId`; if absent throws `Origin Location Id Not Found - …`.

## Response

Reads `body.location`: `name`, `phone`, `address1`, `address2`, `zip`, `city`, `province || province_code`, `country`, `country_code`.

## Validation & errors

On error → Sentry `SHOPIFY_CUSTOMER_INTEGRATION_LOCATION_FETCH_API` then throws `wrongInputError('Could not fetch the origin locaiton for id : …')`. No retry.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
