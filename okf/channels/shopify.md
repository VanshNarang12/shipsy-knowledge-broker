---
type: Integration
title: Shopify
description: Shopify sales-channel integration — a dedicated multi-tenant app (shopify-v3) plus built-in org-level and customer-portal integrations in projectx.
owner: channel-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from a code sweep of shopify-v3 + alpha-projectx. UNVERIFIED.
sources:
  - shopify-v3/web/shopify.js
  - shopify-v3/web/config.js
  - shopify-v3/web/index.js
  - shopify-v3/web/gdpr.js
  - shopify-v3/web/api/sendProjectXRequest.js
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-token-util.js
  - alpha-projectx/common/models/external-api-parts/shopify-integration/index.js
  - alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js
  - alpha-projectx/common/domain-models/external-api-access/external-api-auth.js
  - alpha-projectx/common/models/ecommerce-integration-parts/shopify-gdpr-webhooks.js
  - alpha-projectx/common/models/customer-analytics-parts/customer-login.js
repos: [shopify-v3, alpha-projectx]
tags: [channel, ecommerce, shopify, webhook, oauth, gdpr]
---

## What this is

Shopify storefront integration. There are **two distinct implementations**:

- **A — `shopify-v3`:** a dedicated multi-tenant Shopify app (one Shopify app per Shipsy
  organisation) built on `@shopify/shopify-app-express@1.0.0` + `@shopify/shopify-api@7.5.0`, with
  MongoDB session storage. It ingests order data (pull-based) and pushes it to Shipsy ProjectX.
- **B — `alpha-projectx`:** built-in Shopify handling with **two parallel modes** —
  *org-level* ("external_shopify", legacy single-app-per-org, token on `ActiveShops`) and
  *customer-portal* (per-customer multi-store, token on `ActiveCustomerShops`, supports dynamic
  OAuth token refresh).

> **Shopify-owned vs Shipsy-owned:** Admin API + OAuth callbacks are Shopify-owned
> (`https://<store>/admin/...`). Everything at `*.shipsy.in` / `*.shipsy.io` (ProjectX dashboard,
> the shopify-v3 org host) and AWS is internal.

## Authentication / OAuth

| | shopify-v3 (A) | projectx (B) |
|---|---|---|
| Model | `@shopify/shopify-app-express` OAuth (authorize + callback) | `client_credentials` token refresh; also accepts a directly-supplied token |
| Per-tenant | one app per org, `apiKey`/`apiSecret` per org | per-store `apiKey`/`apiSecret`/`token` on `ActiveCustomerShops`; legacy `offlineToken` on `ActiveShops` |
| OAuth paths | `/api/auth`, `/api/auth/callback` (shopify.js:40-46) | `POST https://<store>/admin/oauth/access_token` grant `client_credentials` (shopify-token-util.js:38-44) |
| Scopes | fulfillment/orders/products read+write (config.js:50) | none set in code (only client_credentials) |
| Sessions | MongoDB `MongoDBSessionStorage` (shopify.js:48-51) | tokens persisted on loopback models; 10-min expiry buffer |
| Tenant resolution | `Host` header subdomain → `req.shopify` (shopify.js:84-116) | `x-shopify-shop-domain` header (external-api-auth.js:192,218) |

Outbound Admin API calls in both use header **`X-Shopify-Access-Token`** + `Content-Type: application/json`.

## Admin API calls Shipsy makes

**A — shopify-v3** (via the SDK client, API version = `LATEST_API_VERSION`):
- REST: `Product.count`, `Order.all` (by ids), `FulfillmentOrder.all` (by order_id) — index.js:95,173,223.
- GraphQL: `fulfillmentCreateV2` (create fulfillment / add tracking), `orderMetafields` (reads
  `custom/national_address_code`), `productCreate` (demo generator) — index.js:121-209, product-creator.js:73.

**B — projectx** (REST via `request-promise`; API version `customer_portal_shopify.api_version` default `2023-07`, or `SHOPIFY_CONFIG.SHOPIFY_API_VERSION`):

| Method | Path | Source |
|---|---|---|
| GET | `/admin/api/<ver>/shop.json` | index.js:490 |
| POST | `/admin/api/<ver>/webhooks.json` (register topics) | index.js:520,536; customer-login.js:2227,2243,2258 |
| GET | `/admin/api/<ver>/orders/<id>/fulfillment_orders.json` | shopify-org-level-util.js:403 |
| GET | `/admin/api/<ver>/fulfillment_orders/<id>/fulfillments.json` | shopify-org-level-util.js:189 |
| GET | `/admin/api/<ver>/locations/<id>.json` | shopify-org-level-util.js:600 |
| POST | `/admin/api/<ver>/orders/<orderId>/fulfillments/<fid>/events.json` (fulfillment event status) | shopify-status-update.js:109; send-status-update.js:97 |
| POST | `/admin/api/<ver>/fulfillments.json` (create fulfillment + tracking) | shopify-status-update.js:228 |
| POST | `/admin/api/<ver>/fulfillments/<id>/update_tracking.json` | shopify-status-update.js:238 |
| POST | `/admin/oauth/access_token` (token refresh) | shopify-token-util.js:38 |

Tracking body defaults carrier `company: 'DTDC'`, `url` = `https://tracking.dtdc.com/...`
(overridable via `ecommerce_plugin_config.external_tracking_url`) — shopify-status-update.js:208-225.

## Webhooks Shopify sends to Shipsy

**A — shopify-v3:** only **`APP_UNINSTALLED`** (→ deletes Mongo sessions, notifies ProjectX
`REMOVE_ACTIVE_SHOP`) and the three GDPR topics. **No `orders/create`/fulfillment business
webhooks** — order ingestion is pull-based (REST `Order.all`). HMAC is verified by the SDK
(`api.webhooks.process` / `processWebhooks`), not custom code (index.js:60-87).

**B — projectx:** registers `orders/fulfilled`, `orders/cancelled`, `orders/updated`,
`orders/create` (index.js:515,531; customer-login.js:2220-2253). Inbound loopback endpoints:
`/consignment/shopify/upload/softdata`, `/cancel`, `/upload|update|create/softdataCustomerPortal`,
`/check/shop`, `/update/token` (index.js:653-888). Topic routed via `x-shopify-topic` header;
payload mapped by `convertShopifyWebhookToShipsy` (shopify-integration-utils.js:5).
- **HMAC:** `authenticateExternalShopifyWebhook` computes `HMAC-SHA256(rawBody)` with
  `SHOPIFY_CONFIG.SHOPIFY_APP_SECRET_KEY` vs `x-shopify-hmac-sha256` (external-api-auth.js:113-122).
- ⚠ **The customer-portal softdata routes attach only the store-resolver, NOT the HMAC verifier**
  (index.js:811,838,864) — i.e. no HMAC verification on those three inbound routes per the evidence.
  Flag for review.

## GDPR / compliance webhooks

Both implementations declare the three mandatory topics (`customers/data_request`,
`customers/redact`, `shop/redact`):
- **shopify-v3:** handlers acknowledge (`JSON.parse` + return) but perform **no** redaction/export
  action (gdpr.js:10-82). Flag: registered + HMAC-verified by SDK, but not acted upon.
- **projectx:** `_verifyWebhookAndCreateObject` persists each request to `ShopifyGdprRequests`,
  Slack-notifies `SHOPIFY_GDPR_SLACK_HOOK`, and verifies HMAC using org config `shopify_app_secret`
  — but hashes `JSON.stringify(params)`, **not** the raw body (differs from the webhook path above)
  — gdpr-webhooks.js:8-35.

## Downstream (where the data goes) — shopify-v3

- **Shipsy ProjectX** is the primary sink: all calls via `sendProjectxRequest` /
  `sendProjectxLabelRequest` to `projectXConfig.baseURL` (default `https://demodashboardapi.shipsy.in`)
  with an `api-key` header + `shop-origin`/`shop-name`/`organisation-id`. Endpoints in
  `web/api/routes.js` (`ecommerce/shopify/*`: connect, getshopdata, softdata, getawbnumber,
  shippinglabel, cancelconsignment, tracking, …).
- **AWS Firehose** request/response logging (`shopify-v3-request-logs-delivery-stream-demo`,
  us-west-2); optional **AWS Secrets Manager** vault path (inactive in committed config).

## API endpoints (per-endpoint detail)

Each endpoint below is its own `API Endpoint` concept with request payload, response fields and
validation/error handling.

**Outbound (Admin API calls Shipsy makes):**
[OAuth token](./shopify-oauth-token.md) ·
[Get shop](./shopify-get-shop.md) ·
[Register webhooks](./shopify-register-webhooks.md) ·
[Get fulfillment orders](./shopify-get-fulfillment-orders.md) ·
[Get fulfillments](./shopify-get-fulfillments.md) ·
[Get location](./shopify-get-location.md) ·
[Get order details](./shopify-get-orders.md) ·
[Products (count/create)](./shopify-products.md) ·
[Create fulfillment / add tracking](./shopify-create-fulfillment.md) ·
[Update tracking](./shopify-update-tracking.md) ·
[Fulfillment event](./shopify-fulfillment-event.md)

**Inbound (webhooks Shipsy receives):**
[Order → softdata](./shopify-webhook-order-softdata.md) ·
[Cancel](./shopify-webhook-cancel.md) ·
[Customer-portal softdata](./shopify-webhook-customer-portal-softdata.md) ·
[APP_UNINSTALLED](./shopify-app-uninstalled.md) ·
[GDPR](./shopify-gdpr-webhooks.md) ·
[Webhook HMAC verification](./shopify-webhook-hmac.md)

**Management (Shipsy-exposed):**
[Store management (check/token)](./shopify-store-management.md)

## Not yet documented

- The Shopify→Shipsy order field mapping (`convertShopifyWebhookToShipsy`) is not captured here.
- Pull-based order ingestion timing/trigger in shopify-v3, and retry/idempotency, are not captured.
- Confirm the two API-version sources and which implementation is authoritative per deployment.

## Security & correctness flags (act on these)

- **shopify-v3 committed plaintext secrets** in `web/config.js`: per-org Shopify `apiKey`/`apiSecret`
  (orgs `dtdc`, `shipsyflamingo`, `connect`, lines 7-8,14-15,21-22), MongoDB creds (42-48), AWS
  `accessKeyId`/`secretAccessKey` (37-38), ProjectX api-key (29,32). **Rotate.** (projectx has **no**
  hardcoded Shopify secrets — all from org/app config.)
- **Missing HMAC** on projectx customer-portal softdata routes (above) — inbound spoofing risk.
- **GDPR no-op** in shopify-v3 — mandatory webhooks acknowledged but not acted on.
- Minor: hardcoded `organisationId: 'shipsyflamingo'` (projectx index.js:465); `shopify.app.toml`
  scopes (`write_products`) disagree with runtime `config.js` scopes; `x-application-name` header
  sent as `undefined` in shopify-v3.

## Provenance

> Drafted by a model from code evidence across two repos. **Unverified** — no `verified` block. A
> human (channel-integrations) must confirm against the cited sources — especially which
> implementation is live, the API versions, and the HMAC/GDPR flags — and add verification
> (`actor: human`) on merge to promote to `stable`.
