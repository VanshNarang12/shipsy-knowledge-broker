---
type: API Endpoint
title: "Shopify APP_UNINSTALLED webhook"
description: "Inbound app/uninstalled webhook — clears sessions and deregisters the shop."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - shopify-v3/web/shopify.js:54-75
  - shopify-v3/web/index.js:75-87
repos: [shopify-v3]
tags: [shopify, api-endpoint, webhook, uninstall]
---

## Endpoint

`POST /webhooks` (topic `APP_UNINSTALLED`, SDK-registered).

**Direction:** Inbound — Shopify → Shipsy

## Authentication

HMAC-SHA256 performed by the `@shopify/shopify-api` SDK (`api.webhooks.process`). Route uses `express.text` so the raw body is available for HMAC.

## Request payload

Callback `(topic, shop, body, webhookId, apiVersion)` — the app acts on `shop` only; `body` is not parsed.

## Response

Written by the SDK processor. On success: deletes the shop's Mongo sessions and calls ProjectX `REMOVE_ACTIVE_SHOP` (`{ organisationId, shop, source: 'shopify_v2' }`).

## Validation & errors

Route try/catch only `console.log(error.message)` — errors logged, not surfaced. No app-level validation.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
