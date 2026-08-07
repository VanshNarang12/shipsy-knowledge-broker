---
type: API Endpoint
title: "Shopify fulfillment event (status update)"
description: "Pushes a delivery status event onto a Shopify fulfillment."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/customer-portal-shopify-changes/shopify-status-update.js:105-130
  - alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/shopify-webhooks/send-status-update.js:93-131
repos: [alpha-projectx]
tags: [shopify, api-endpoint, status, fulfillment]
---

## Endpoint

`POST https://<store>/admin/api/<version>/orders/<orderId>/fulfillments/<fid>/events.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token`: customer-portal uses `accessToken` (`timeout: 10000`); org-level uses `offlineToken` from `ActiveShopsSecondary` (`timeout: 30000`).

## Request payload

Body `{ event: { status: <shopifyStatus> } }`. `shopifyStatus` = `shopify_status_mapping[eventType]`.

## Response

Not read in the preprocessor; the shared queue sender reads `statusCode` + `body`.

## Validation & errors

Preprocessor throws `wrongInputError`/`Error` for missing referenceNumber/eventType/consignment/storeUrl/orderId/fulfillmentId/customer/token; on throw returns `{ toSend: false }` (Sentry-logged; org-level also optionally Slacks `SHOPIFY_STATUS_SLACK_WEBHOOK`).
**Queue retry (shared, endpoints of this family):** sender returns `shouldRetry` — 2xx=success, 4xx=no retry, 5xx/other/timeout(statusCode 0)=retry. `maxRetries`/`retryStrategy`/`retryDelay`/`retryFactor` are org-config-driven (values not in code). No explicit 429 handling.

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
