#!/usr/bin/env python3
"""Generator for per-endpoint OKF `API Endpoint` concepts for Shopify.

Every field below is code-derived from the backend_repos sweep (shopify-v3 + alpha-projectx).
Nothing is invented: where the code does not reveal a schema, the file says so. All concepts are
status: draft with a `generated` (machine) block and NO `verified` block. No secret values appear.

Files are written flat as okf/channels/shopify-<slug>.md and linked from the Shopify hub
(okf/channels/shopify.md). This script owns ONLY these endpoint files; it does not touch the
directory index (generate_concepts.py owns that).
"""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "okf" / "channels"
TS = "2026-08-07T00:00:00Z"
STALE = "2026-11-05"
MODEL = "claude-opus-4-8"

E = []
def add(**kw): E.append(kw)

# ── OUTBOUND: Shopify Admin API calls Shipsy makes ──────────────────────────────

add(slug="oauth-token", title="Shopify OAuth token (client_credentials)",
    desc="Obtains a Shopify Admin API access token via the client_credentials grant.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "oauth", "auth"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-token-util.js:37-56",
             "alpha-projectx/common/models/customer-analytics-parts/customer-login.js:2167-2198"],
    endpoint="`POST https://<store>/admin/oauth/access_token`",
    auth="None on this call (it *obtains* the token). Uses per-store `apiKey`/`apiSecret`.",
    request="Form body: `{ grant_type: 'client_credentials', client_id: <apiKey>, client_secret: <apiSecret> }`.\n"
            "Only called when `apiKey && apiSecret && useDynamicAccessToken` and the cached token is missing/expired "
            "(10-min expiry buffer, `TOKEN_EXPIRY_BUFFER_MS`).",
    response="Reads `access_token` and `expires_in` (defaults to 86399s if absent). Token cached in-memory and "
             "persisted via `updateAttributes` when available.",
    errors="- 200-with-no-token → throws `Invalid OAuth response: <body>`.\n"
           "- On failure sets `accessTokenError`, falls back to the existing token if present, else throws "
           "`Shopify token refresh failed and no existing token available for store: <storeUrl>`.\n"
           "- No retry loop. Onboarding wrapper logs Sentry `CUSTOMER_PORTAL_SHOPIFY_OAUTH_ERROR` and throws "
           "`wrongInputError('Failed to fetch the token … check the API key and secret')`.")

add(slug="get-shop", title="Shopify get shop details",
    desc="Fetches store profile details (name, address, contact) on install/token update.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "shop"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:485-512"],
    endpoint="`GET https://<store>/admin/api/<version>/shop.json`",
    auth="Header `X-Shopify-Access-Token: <token>` + `Content-Type: application/json`. Version from "
         "`SHOPIFY_CONFIG.SHOPIFY_API_VERSION`.",
    request="None (GET). Only runs when a `token` is present.",
    response="Reads `body.shop`: `name || shop_owner`, `email`, `province || province_code`, "
             "`country || country_code || country_name`, `address1`, `address2`, `zip`, `city`, `phone`, "
             "`latitude`, `longitude` → stored as `shopDetails`.",
    errors="No per-request status check. Any error posts to Slack `SHOPIFY_CONFIG.ECOMMERCE_SLACK_WEBHOOK`. No retry.")

add(slug="register-webhooks", title="Shopify register webhooks",
    desc="Registers order webhook subscriptions (orders/fulfilled, cancelled, updated, create) on the store.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx", "shopify-v3"],
    tags=["shopify", "api-endpoint", "webhook", "registration"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:513-544",
             "alpha-projectx/common/models/customer-analytics-parts/customer-login.js:2207-2270",
             "shopify-v3/web/index.js:44-58 (SDK api.webhooks.register on OAuth callback)"],
    endpoint="`POST https://<store>/admin/api/<version>/webhooks.json`",
    auth="Header `X-Shopify-Access-Token: <token>` + `Content-Type: application/json`.",
    request="Body `{ webhook: { topic, address } }`.\n"
            "- Org-level (index.js): `orders/fulfilled` → `order_fulfil_webhook_url`; `orders/cancelled` → "
            "`order_cancel_webhook_url`.\n"
            "- Customer-portal (customer-login.js), `address` under `customer_portal_shopify.base_url_for_webhook`: "
            "`orders/fulfilled` → `…/upload/softdataCustomerPortal`; `orders/updated` → `…/update/softdataCustomerPortal`; "
            "`orders/create` → `…/create/softdataCustomerPortal`.\n"
            "- shopify-v3 registers via the SDK (`api.webhooks.register`) — APP_UNINSTALLED + GDPR only.",
    response="Only the raw `.body` of each response is stored (`orderFulfilWebhookResponse`, etc.). No field inspection.",
    errors="No status-code check. Org-level failures → Slack. Customer-portal failures → Sentry "
           "`CUSTOMER_PORTAL_SHOPIFY_WEBHOOK_ERROR` + throw `wrongInputError('Error while creating webhooks in Shopify')`. No retry.")

add(slug="get-fulfillment-orders", title="Shopify get fulfillment orders",
    desc="Lists the fulfillment orders for a Shopify order.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx", "shopify-v3"],
    tags=["shopify", "api-endpoint", "fulfillment"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js:402-425",
             "shopify-v3/web/index.js:223-232 (SDK FulfillmentOrder.all)"],
    endpoint="`GET https://<store>/admin/api/<version>/orders/<id>/fulfillment_orders.json`",
    auth="Header `X-Shopify-Access-Token: <token>`. Version = `customer_portal_shopify.api_version` (default `2023-07`).",
    request="None (GET). `order_id` = the Shopify order id.",
    response="projectx reads `body.fulfillment_orders[]`: `.status` (`open`/`closed`), `.line_items[].line_item_id`, "
             "`.id` (used as `name`). shopify-v3 returns the SDK result keyed by `order_id` (`fulfillmentOrderDataMap`).",
    errors="projectx: `timeout: 5000`, `simple: true` (non-2xx rejects) → Sentry "
           "`SHOPIFY_CUSTOMER_INTEGRATION_FULFILLMENT_ORDER_FETCH_API`, continues with empty result. No retry.")

add(slug="get-fulfillments", title="Shopify get fulfillments",
    desc="Lists fulfillments for a fulfillment order (used to detect cancelled/closed state).",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "fulfillment"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js:188-259"],
    endpoint="`GET https://<store>/admin/api/<version>/fulfillment_orders/<id>/fulfillments.json`",
    auth="Header `X-Shopify-Access-Token: <token>`. `timeout: 5000`, `simple: true`.",
    request="None (GET). Called only when `isFulfillmentOrderClosed`.",
    response="Reads `body.fulfillments[]`: `[0].status` (`cancelled`), `.name`, `.id`.",
    errors="On error → Sentry `SHOPIFY_CUSTOMER_INTEGRATION_FULFILLMENT_FETCH_API`, defaults to `[]`; downstream throws "
           "`Fulfillment Not Found - <salesOrderNumber>` if empty. No retry.")

add(slug="get-location", title="Shopify get location",
    desc="Fetches an origin location's address for a fulfillment.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "location"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-org-level-util.js:599-625"],
    endpoint="`GET https://<store>/admin/api/<version>/locations/<id>.json`",
    auth="Header `X-Shopify-Access-Token: <token>`. `timeout: 5000`, `simple: true`.",
    request="None (GET). Requires `originLocationId`; if absent throws `Origin Location Id Not Found - …`.",
    response="Reads `body.location`: `name`, `phone`, `address1`, `address2`, `zip`, `city`, "
             "`province || province_code`, `country`, `country_code`.",
    errors="On error → Sentry `SHOPIFY_CUSTOMER_INTEGRATION_LOCATION_FETCH_API` then throws "
           "`wrongInputError('Could not fetch the origin locaiton for id : …')`. No retry.")

add(slug="get-orders", title="Shopify get order details",
    desc="Fetches orders by id and enriches each with the national_address_code metafield.",
    direction="Outbound — Shipsy → Shopify", repos=["shopify-v3"],
    tags=["shopify", "api-endpoint", "orders", "graphql"],
    sources=["shopify-v3/web/index.js:160-243 (Order.all + orderMetafields)"],
    endpoint="REST `GET /admin/api/<version>/orders.json?ids=…[&fields=…]` (SDK `Order.all`) + GraphQL `orderMetafields`.",
    auth="SDK session (`res.locals.shopify.session`); `/api/*` gated by `validateAuthenticatedSession()`.",
    request="Body: `{ orderIds[], fetchFulfilmentOrder=false, fields=[] }`. `Order.all({ ids, [fields] })`. "
            "GraphQL `orderMetafields(ids, namespace='custom', key='national_address_code')`.",
    response="Returns `{ success, orderDetails: { orderDataFromShopify, [fulfillmentOrderDataMap] }, error }`. "
             "Each order gets `national_address_code` from the metafield map (empty string if missing).",
    errors="Outer try/catch → HTTP 500 `error: { message, reason }`. The metafield fetch is best-effort — a failure "
           "is logged (`metafield fetch failed`) and swallowed (map stays `{}`), it does NOT fail the request.")

add(slug="products", title="Shopify products (count / create)",
    desc="Counts products and creates demo products (sample/scaffold endpoints).",
    direction="Outbound — Shipsy → Shopify", repos=["shopify-v3"],
    tags=["shopify", "api-endpoint", "products", "graphql"],
    sources=["shopify-v3/web/index.js:95-114", "shopify-v3/web/product-creator.js:72-122"],
    endpoint="REST `GET /admin/api/<version>/products/count.json` (`Product.count`); GraphQL `productCreate` mutation.",
    auth="SDK session; `/api/*` gated by `validateAuthenticatedSession()`.",
    request="`Product.count({ session })` — no params. `productCreate` variables "
            "`{ input: { title: <random>, variants: [{ price: <random> }] } }`, looped `count` times (default 5).",
    response="`Product.count` returns Shopify's `{ count }` verbatim. `productCreate` selects `product { id }` — but "
             "the response is discarded by app code.",
    errors="`products/count`: no try/catch (SDK/network failure surfaces as 500). `productCreate`: rethrows "
           "GraphqlQueryError with response detail; route returns 500 `error`. GraphQL `userErrors` are NOT treated "
           "as failures (still HTTP 200).")

add(slug="create-fulfillment", title="Shopify create fulfillment / add tracking",
    desc="Creates a fulfillment with DTDC tracking (REST in projectx; GraphQL fulfillmentCreateV2 in shopify-v3).",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx", "shopify-v3"],
    tags=["shopify", "api-endpoint", "fulfillment", "tracking"],
    sources=["alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/customer-portal-shopify-changes/shopify-status-update.js:216-250",
             "shopify-v3/web/index.js:116-158 (GraphQL fulfillmentCreateV2)"],
    endpoint="projectx REST `POST /admin/api/<version>/fulfillments.json`; shopify-v3 GraphQL `fulfillmentCreateV2`.",
    auth="Header `X-Shopify-Access-Token: <accessToken>`. projectx `timeout: 10000`.",
    request="projectx body: `{ fulfillment: { notify_customer: true, tracking_info: { company: 'DTDC', number: "
            "<referenceNumber>, url: <trackingUrl> }, line_items_by_fulfillment_order: [{ fulfillment_order_id }] } }` "
            "(the `line_items_by_fulfillment_order` field is present only on the not-yet-fulfilled branch). "
            "`trackingUrl` defaults to a DTDC URL unless `ecommerce_plugin_config.external_tracking_url` is set.\n"
            "shopify-v3: mutation `fulfillmentCreateV2($fulfillment: FulfillmentV2Input!)` with variables "
            "`{ fulfillment: orderDataForTracking.mutationInput }` — the `FulfillmentV2Input` fields are supplied by "
            "the caller and are **not visible in this file**.",
    response="shopify-v3 selects `fulfillment { id name order { id } status createdAt }` + `userErrors { field message }` "
             "but does not branch on `userErrors`. projectx: response handled by the queue sender (statusCode-based).",
    errors="projectx preprocessor throws `wrongInputError` for missing referenceNumber/consignment/fulfillmentId/"
           "storeUrl/customer/linkedShop/accessToken; on throw returns `{ toSend: false }`. shopify-v3: 500 "
           "`error: { message, reason }`; GraphQL userErrors do NOT fail the call. Retry via queue (see "
           "[fulfillment event](./shopify-fulfillment-event.md)).")

add(slug="update-tracking", title="Shopify update fulfillment tracking",
    desc="Updates tracking on an already-fulfilled Shopify order.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "tracking", "fulfillment"],
    sources=["alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/customer-portal-shopify-changes/shopify-status-update.js:166-238"],
    endpoint="`POST https://<store>/admin/api/<version>/fulfillments/<id>/update_tracking.json`",
    auth="Header `X-Shopify-Access-Token: <accessToken>`. `timeout: 10000`.",
    request="Body `{ fulfillment: { notify_customer: true, tracking_info: { company: 'DTDC', number: <referenceNumber>, "
            "url: <trackingUrl> } } }` (no `line_items_by_fulfillment_order`). Used when "
            "`extra_details.shopify_fulfillment_id` exists; `<id>` = that fulfillment id.",
    response="Handled by the shared queue sender (statusCode-based).",
    errors="Same preprocessor validation and `{ toSend: false }` behaviour as [create fulfillment](./shopify-create-fulfillment.md).")

add(slug="fulfillment-event", title="Shopify fulfillment event (status update)",
    desc="Pushes a delivery status event onto a Shopify fulfillment.",
    direction="Outbound — Shipsy → Shopify", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "status", "fulfillment"],
    sources=["alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/customer-portal-shopify-changes/shopify-status-update.js:105-130",
             "alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/shopify-webhooks/send-status-update.js:93-131"],
    endpoint="`POST https://<store>/admin/api/<version>/orders/<orderId>/fulfillments/<fid>/events.json`",
    auth="Header `X-Shopify-Access-Token`: customer-portal uses `accessToken` (`timeout: 10000`); org-level uses "
         "`offlineToken` from `ActiveShopsSecondary` (`timeout: 30000`).",
    request="Body `{ event: { status: <shopifyStatus> } }`. `shopifyStatus` = `shopify_status_mapping[eventType]`.",
    response="Not read in the preprocessor; the shared queue sender reads `statusCode` + `body`.",
    errors="Preprocessor throws `wrongInputError`/`Error` for missing referenceNumber/eventType/consignment/storeUrl/"
           "orderId/fulfillmentId/customer/token; on throw returns `{ toSend: false }` (Sentry-logged; org-level also "
           "optionally Slacks `SHOPIFY_STATUS_SLACK_WEBHOOK`).\n"
           "**Queue retry (shared, endpoints of this family):** sender returns `shouldRetry` — 2xx=success, 4xx=no "
           "retry, 5xx/other/timeout(statusCode 0)=retry. `maxRetries`/`retryStrategy`/`retryDelay`/`retryFactor` are "
           "org-config-driven (values not in code). No explicit 429 handling.")

# ── INBOUND: webhooks Shipsy receives ───────────────────────────────────────────

add(slug="webhook-order-softdata", title="Shopify order webhook → softdata (org-level)",
    desc="Inbound orders/fulfilled webhook that converts a Shopify order into a Shipsy consignment.",
    direction="Inbound — Shopify → Shipsy", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "webhook", "orders", "mapping"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:240-324,759",
             "alpha-projectx/common/models/external-api-parts/shopify-integration/shopify-integration-utils.js:5-106 (convertShopifyWebhookToShipsy)"],
    endpoint="`POST /consignment/shopify/upload/softdata` (Shipsy-exposed; registered as a Shopify webhook address).",
    auth="HMAC via [webhook HMAC](./shopify-webhook-hmac.md) (`authenticateExternalShopifyWebhook`) **then** store "
         "resolution by `x-shopify-shop-domain` (`ActiveShopsSecondary`).",
    request="Body = raw Shopify order object. Fields consumed by the mapping below; `params.name` = customer reference.",
    response="Always returns HTTP 200 `{ status: 'OK', loggingParams }` — even on internal failure (errors captured "
             "into the request log, not surfaced). Duplicate or disabled-integration → silent `{ status: 'OK' }`.",
    errors="`assert(organisationId)`, `assert(extendedModels)`. Default customer missing → `Default customer not found "
            "or set!`. Mapping failure → thrown then logged as FAILED. Duplicate keyed on "
            "`(organisation, customer_reference_number, webhook_type)`.",
    mapping=True)

add(slug="webhook-cancel", title="Shopify cancel webhook",
    desc="Inbound orders/cancelled webhook that cancels the matching Shipsy consignment.",
    direction="Inbound — Shopify → Shipsy", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "webhook", "cancel"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:329-429,786"],
    endpoint="`POST /consignment/shopify/cancel` (Shipsy-exposed).",
    auth="HMAC ([webhook HMAC](./shopify-webhook-hmac.md)) + store resolution by `x-shopify-shop-domain`.",
    request="Body = Shopify order; only `params.name` (→ `customer_reference_number`) is read.",
    response="Always HTTP 200 `{ status: 'OK', loggingParams }`. Disabled/duplicate → silent `{ status: 'OK' }`.",
    errors="Consignment not found → `Consignment not found - Cannot process cancellation request!`. Cancellation runs "
           "in a READ_COMMITTED transaction (30s) with `cancelReason: 'CANCELLED_BY_CLIENT'`, "
           "`userType: 'client_external_shopify'`; rollback + FAILED log on error.")

add(slug="webhook-customer-portal-softdata", title="Shopify customer-portal softdata webhooks",
    desc="Inbound orders/create|updated|fulfilled webhooks for the customer-portal (multi-store) flow.",
    direction="Inbound — Shopify → Shipsy", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "webhook", "customer-portal"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:163-229,597-625,812-888"],
    endpoint="`POST /consignment/shopify/{upload,update,create}/softdataCustomerPortal` (Shipsy-exposed).",
    auth="⚠ **Only** store resolution (`setLinkedStoreExternalShopifyCustomerApi`, `ActiveCustomerShops`). "
         "**No HMAC verification** is attached to these routes — flagged for review.",
    request="Body = Shopify order; `params.shop` set to `shopURL`. Mapped by `convertShopifyWebhookToShipsyForOrg` "
            "(a different mapper than the org-level one — its field mapping was not read here; mark as a gap).",
    response="Always HTTP 200 `{ status: 'OK', loggingParams }`.",
    errors="`assert(organisationId)`, `assert(customerId)`. `customer not found!`; portal disabled → `{ status: 'OK' }`; "
           "missing shop URL → `Shop URL is not present in request headers`; unmapped store → "
           "`Shop URL is not mapped to any customer of organisation`; inactive store → "
           "`This store is marked inactive by customer!!!`.")

add(slug="app-uninstalled", title="Shopify APP_UNINSTALLED webhook",
    desc="Inbound app/uninstalled webhook — clears sessions and deregisters the shop.",
    direction="Inbound — Shopify → Shipsy", repos=["shopify-v3"],
    tags=["shopify", "api-endpoint", "webhook", "uninstall"],
    sources=["shopify-v3/web/shopify.js:54-75", "shopify-v3/web/index.js:75-87"],
    endpoint="`POST /webhooks` (topic `APP_UNINSTALLED`, SDK-registered).",
    auth="HMAC-SHA256 performed by the `@shopify/shopify-api` SDK (`api.webhooks.process`). Route uses "
         "`express.text` so the raw body is available for HMAC.",
    request="Callback `(topic, shop, body, webhookId, apiVersion)` — the app acts on `shop` only; `body` is not parsed.",
    response="Written by the SDK processor. On success: deletes the shop's Mongo sessions and calls ProjectX "
             "`REMOVE_ACTIVE_SHOP` (`{ organisationId, shop, source: 'shopify_v2' }`).",
    errors="Route try/catch only `console.log(error.message)` — errors logged, not surfaced. No app-level validation.")

add(slug="gdpr-webhooks", title="Shopify GDPR webhooks",
    desc="The three mandatory GDPR webhooks: customers/data_request, customers/redact, shop/redact.",
    direction="Inbound — Shopify → Shipsy", repos=["shopify-v3", "alpha-projectx"],
    tags=["shopify", "api-endpoint", "webhook", "gdpr", "compliance"],
    sources=["shopify-v3/web/gdpr.js:1-83",
             "alpha-projectx/common/models/ecommerce-integration-parts/shopify-gdpr-webhooks.js:8-135"],
    endpoint="`POST /customers/data_request`, `POST /customers/redact`, `POST /shop/redact`.",
    auth="shopify-v3: HMAC by the SDK (`processWebhooks`), handlers do nothing else. projectx: self-verifies in "
         "`_verifyWebhookAndCreateObject` using the **org-level** `shopify_app_secret`, hashing `JSON.stringify(params)` "
         "(NOT the raw body — differs from the order webhooks).",
    request="Body = Shopify GDPR payload. Documented shapes: data_request `{ shop_id, shop_domain, orders_requested[], "
            "customer{ id, email, phone }, data_request{ id } }`; redact `{ shop_id, shop_domain, customer{…}, "
            "orders_to_redact[] }`; shop_redact `{ shop_id, shop_domain }`.",
    response="Returns `{ status: 'OK' }`.",
    errors="⚠ shopify-v3 handlers `JSON.parse` the body and **do nothing** — mandatory webhooks are acknowledged but "
           "perform NO redaction/export. projectx persists each request to `ShopifyGdprRequests`, Slacks "
           "`SHOPIFY_GDPR_SLACK_HOOK`, and throws `HASH_DIGEST_MISMATCH` on HMAC mismatch.")

add(slug="webhook-hmac", title="Shopify inbound webhook HMAC verification",
    desc="How Shipsy verifies authenticity of inbound Shopify webhooks, and which routes are covered.",
    direction="Validation — inbound", repos=["alpha-projectx", "shopify-v3"],
    tags=["shopify", "api-endpoint", "webhook", "hmac", "security"],
    sources=["alpha-projectx/common/domain-models/external-api-access/external-api-auth.js:113-126",
             "alpha-projectx/common/models/ecommerce-integration-parts/shopify-gdpr-webhooks.js:8-35"],
    endpoint="Validation layer for inbound webhooks (not a single URL).",
    auth="n/a",
    request="`authenticateExternalShopifyWebhook`: `HMAC-SHA256(rawBody)` with app-level "
            "`SHOPIFY_CONFIG.SHOPIFY_APP_SECRET_KEY`, compared to header `x-shopify-hmac-sha256`.",
    response="On mismatch throws `authenticationError('Webhook Validation Failed')`.",
    errors="**Coverage (from code):**\n"
           "- ✅ Attached: [order softdata](./shopify-webhook-order-softdata.md), [cancel](./shopify-webhook-cancel.md).\n"
           "- ⚠ NOT attached: the three [customer-portal softdata](./shopify-webhook-customer-portal-softdata.md) routes, "
           "`check/shop`, `update/token`.\n"
           "- GDPR routes self-verify with the **org-level** `shopify_app_secret`, hashing `JSON.stringify(params)` "
           "instead of the raw body. `helper.authenticationError` HTTP envelope not read (gap).")

# ── MANAGEMENT: Shipsy-exposed helper endpoints ─────────────────────────────────

add(slug="store-management", title="Shopify store management (check / token)",
    desc="Shipsy-exposed endpoints to check a linked store and set/clear its offline token.",
    direction="Management — Shipsy-exposed", repos=["alpha-projectx"],
    tags=["shopify", "api-endpoint", "store", "token"],
    sources=["alpha-projectx/common/models/external-api-parts/shopify-integration/index.js:444-594,653,678"],
    endpoint="`POST /consignment/shopify/check/shop` and `POST /consignment/shopify/update/token`.",
    auth="`check/shop`: store resolution only (no HMAC). `update/token`: **no beforeRemote at all** — reads creds from "
         "the body.",
    request="`check/shop`: body required; returns `{ status: 200 }` (validation is the store lookup). "
            "`update/token`: body `{ shopURL, token }`. On install (token present) it calls "
            "[get shop](./shopify-get-shop.md) and [register webhooks](./shopify-register-webhooks.md), then stores "
            "`offlineToken`; on uninstall (no token) it clears them.",
    response="Both return `{ status: 'OK' }` (or `{ status: 200 }`).",
    errors="Unmapped shop → `Shop URL is not mapped to any organisation`. Whitelist via "
           "`SHOPIFY_CONFIG.WHITE_LISTED_SHOP`; whitelisted-create path hardcodes `organisationId: 'shipsyflamingo'` "
           "(and has a code-as-written null-check bug). Errors optionally Slacked to `ECOMMERCE_SLACK_WEBHOOK`.")


# ── Field mapping table (only for the org-level order softdata endpoint) ─────────
MAPPING_TABLE = """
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
"""


def render(e):
    fm = [
        "---",
        "type: API Endpoint",
        f'title: "{e["title"]}"',
        f'description: "{e["desc"]}"',
        "owner: channel-integrations",
        f"timestamp: {TS}",
        "status: draft",
        f"stale_after: {STALE}",
        "generated:",
        "  actor: machine",
        f"  name: {MODEL}",
        "  note: Payload/response/errors drafted from code evidence. UNVERIFIED.",
        "sources:",
    ]
    for s in e["sources"]:
        fm.append(f"  - {s}")
    fm.append(f"repos: [{', '.join(e['repos'])}]")
    fm.append(f"tags: [{', '.join(e['tags'])}]")
    fm.append("---")

    b = [f"\n## Endpoint\n\n{e['endpoint']}\n\n**Direction:** {e['direction']}\n",
         f"## Authentication\n\n{e['auth']}\n",
         f"## Request payload\n\n{e['request']}\n",
         f"## Response\n\n{e['response']}\n",
         f"## Validation & errors\n\n{e['errors']}\n"]
    if e.get("mapping"):
        b.append(MAPPING_TABLE)
    b.append("## Related\n\nPart of the [Shopify integration](./shopify.md).\n")
    b.append("## Provenance\n\n> Drafted by a model from code evidence. **Unverified** — no `verified` block. "
             "Confirm against the cited sources and add human verification on merge.\n")
    return "\n".join(fm) + "\n" + "\n".join(b)


for e in E:
    (CH / f"shopify-{e['slug']}.md").write_text(render(e), encoding="utf-8")

print(f"Wrote {len(E)} Shopify API Endpoint concepts:")
for e in E:
    print(f"  channels/shopify-{e['slug']}.md")
