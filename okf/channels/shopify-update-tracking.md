---
type: API Endpoint
title: "Shopify update fulfillment tracking"
description: "Updates tracking on an already-fulfilled Shopify order."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/customer-portal-shopify-changes/shopify-status-update.js:166-238
repos: [alpha-projectx]
tags: [shopify, api-endpoint, tracking, fulfillment]
---

## Endpoint

`POST https://<store>/admin/api/<version>/fulfillments/<id>/update_tracking.json`

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <accessToken>`. `timeout: 10000`.

## Request payload

Body `{ fulfillment: { notify_customer: true, tracking_info: { company: 'DTDC', number: <referenceNumber>, url: <trackingUrl> } } }` (no `line_items_by_fulfillment_order`). Used when `extra_details.shopify_fulfillment_id` exists; `<id>` = that fulfillment id.

## Response

Handled by the shared queue sender (statusCode-based).

## Validation & errors

Same preprocessor validation and `{ toSend: false }` behaviour as [create fulfillment](./shopify-create-fulfillment.md).

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
