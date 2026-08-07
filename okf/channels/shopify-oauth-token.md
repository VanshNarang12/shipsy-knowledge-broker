---
type: API Endpoint
title: "Shopify OAuth token (client_credentials)"
description: "Obtains a Shopify Admin API access token via the client_credentials grant."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-token-util.js:37-56
  - alpha-projectx/common/models/customer-analytics-parts/customer-login.js:2167-2198
repos: [alpha-projectx]
tags: [shopify, api-endpoint, oauth, auth]
---

## Endpoint

`POST https://<store>/admin/oauth/access_token`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

None on this call (it *obtains* the token). Uses per-store `apiKey`/`apiSecret`.

## Request payload

Form body: `{ grant_type: 'client_credentials', client_id: <apiKey>, client_secret: <apiSecret> }`.
Only called when `apiKey && apiSecret && useDynamicAccessToken` and the cached token is missing/expired (10-min expiry buffer, `TOKEN_EXPIRY_BUFFER_MS`).

## Response

Reads `access_token` and `expires_in` (defaults to 86399s if absent). Token cached in-memory and persisted via `updateAttributes` when available.

## Validation & errors

- 200-with-no-token → throws `Invalid OAuth response: <body>`.
- On failure sets `accessTokenError`, falls back to the existing token if present, else throws `Shopify token refresh failed and no existing token available for store: <storeUrl>`.
- No retry loop. Onboarding wrapper logs Sentry `CUSTOMER_PORTAL_SHOPIFY_OAUTH_ERROR` and throws `wrongInputError('Failed to fetch the token … check the API key and secret')`.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
