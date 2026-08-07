---
type: API Endpoint
title: "Shopify order webhook → softdata (org-level)"
description: "Inbound orders/fulfilled webhook that converts a Shopify order into a Shipsy consignment."
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Payload/response/errors drafted from code evidence. UNVERIFIED.
sources:
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:240-324,759
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-integration-utils.js:5-106 (convertShopifyWebhookToShipsy)
repos: [alpha-projectx]
tags: [shopify, api-endpoint, webhook, orders, mapping]
---

## Endpoint

`POST /consignment/shopify/upload/softdata` (Shipsy-exposed; registered as a Shopify webhook address).

**Direction:** Inbound — Shopify → Shipsy

## Authentication

HMAC via [webhook HMAC](./shopify-webhook-hmac.md) (`authenticateExternalShopifyWebhook`) **then** store resolution by `x-shopify-shop-domain` (`ActiveShopsSecondary`).

## Request payload

Body = raw Shopify order object. Fields consumed by the mapping below; `params.name` = customer reference.

## Response

Always returns HTTP 200 `{ status: 'OK', loggingParams }` — even on internal failure (errors captured into the request log, not surfaced). Duplicate or disabled-integration → silent `{ status: 'OK' }`.

## Validation & errors

`assert(organisationId)`, `assert(extendedModels)`. Default customer missing → `Default customer not found or set!`. Mapping failure → thrown then logged as FAILED. Duplicate keyed on `(organisation, customer_reference_number, webhook_type)`.


## Field mapping (Shopify order → Shipsy consignment)

Via `convertShopifyWebhookToShipsy` (shopify-integration-utils.js:5-106). Config: `default_customer_code`,
`service_type` (default `STANDARD`).

**Consignment (top level)**

| Shopify field | Shipsy field |
|---|---|
| `name` (sanitised) | `customer_reference_number` |
| (config `service_type`) | `service_type_id` |
| constant `forward` | `consignment_type` |
| default customer code | `customer_code` |
| `note` | `description` |
| `line_items.length` | `num_pieces` |
| `total_price` | `declared_value` |
| `currency` | `currency_code` |
| `total_weight` (else `1`) | `weight` |
| `id` | `shopify_order_id` |
| `fulfillments[].id` | `shopify_fulfilments_array` |

**Pieces** (per `line_items[]`): `fulfillable_quantity`→`quantity`, `name`→`description`, `price`→`declared_value`,
`length/width/height = 1`.

**Origin** (`line_items[].origin_location`, fallback `ActiveShopsSecondary.shopDetails`): `name`, `phone`,
`email`, `address1/2`, `zip`→`pincode`, `city`, `province_code`→`state`, `country_code`→`country`.

**Destination** (`shipping_address`): `first_name`+`last_name`→`name`, `phone || customer.phone || params.phone`,
`customer.email`→`email`, `address1/2`, `latitude`, `longitude`, `zip`→`pincode`, `city`,
`province || province_code`→`state`, `country_code`→`country`.

**COD:** `isCod = financial_status !== 'paid'`; if COD → `cod_collection_mode = 'cash'`.
Note: `cod_amount = get(params.total_outstanding)` is called with a single arg in code — effectively `undefined`
(a code-as-written bug worth verifying).

## Related

Part of the [Shopify integration](./shopify.md).

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. Confirm against the cited sources and add human verification on merge.
