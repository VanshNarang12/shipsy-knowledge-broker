---
type: API Endpoint
title: "Shopify create fulfillment / add tracking"
description: "Creates a fulfillment with DTDC tracking (REST in projectx; GraphQL fulfillmentCreateV2 in shopify-v3)."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/customer-portal-shopify-changes/shopify-status-update.js:216-250
  - shopify-v3/web/index.js:116-158 (GraphQL fulfillmentCreateV2)
repos: [alpha-projectx, shopify-v3]
tags: [shopify, api-endpoint, fulfillment, tracking]
---

## Endpoint

projectx REST `POST /admin/api/<version>/fulfillments.json`; shopify-v3 GraphQL `fulfillmentCreateV2`.

**Direction:** Outbound — Shipsy → Shopify

## Authentication

Header `X-Shopify-Access-Token: <accessToken>`. projectx `timeout: 10000`.

## Request payload

projectx body: `{ fulfillment: { notify_customer: true, tracking_info: { company: 'DTDC', number: <referenceNumber>, url: <trackingUrl> }, line_items_by_fulfillment_order: [{ fulfillment_order_id }] } }` (the `line_items_by_fulfillment_order` field is present only on the not-yet-fulfilled branch). `trackingUrl` defaults to a DTDC URL unless `ecommerce_plugin_config.external_tracking_url` is set.
shopify-v3: mutation `fulfillmentCreateV2($fulfillment: FulfillmentV2Input!)` with variables `{ fulfillment: orderDataForTracking.mutationInput }` — the `FulfillmentV2Input` fields are supplied by the caller and are **not visible in this file**.

## Response

shopify-v3 selects `fulfillment { id name order { id } status createdAt }` + `userErrors { field message }` but does not branch on `userErrors`. projectx: response handled by the queue sender (statusCode-based).

## Validation & errors

projectx preprocessor throws `wrongInputError` for missing referenceNumber/consignment/fulfillmentId/storeUrl/customer/linkedShop/accessToken; on throw returns `{ toSend: false }`. shopify-v3: 500 `error: { message, reason }`; GraphQL userErrors do NOT fail the call. Retry via queue (see [fulfillment event](./shopify-fulfillment-event.md)).

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
