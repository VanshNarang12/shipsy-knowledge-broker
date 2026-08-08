---
type: Integration
title: CSC (Common Service Centre) integration
description: DTDC's CSC Cloud integration — CSC OAuth login for VLE agents plus the
  BridgePG encrypted wallet payment/refund flow that drives consignment activation
  and cancellation.
owner: payments-integrations
timestamp: 2026-08-08 00:00:00+00:00
status: draft
stale_after: 2026-11-06
sources:
- alpha-projectx/common/models/customer-analytics-parts/customer-login.js (CustomerAnalytics
  model; I1-I5, O1, O2)
- alpha-projectx/common/models/task-consignment-class/cancel.js (refundCscPayment;
  O4)
- alpha-projectx/lib/encryption/bridgePg.js (BridgePGService)
- alpha-projectx/server/server.js:338 (webhook org-resolution middleware)
- alpha-projectx/server/middleware/get-organisation.js:238 (organisationForCNCAPIs)
- alpha-projectx/common/models/csc-auth-token.json (CscAuthToken)
- alpha-projectx/common/models/csc-payment-details.json (CscPaymentDetails)
- alpha-projectx/server/model-config.json:1380,1384
repos:
- alpha-projectx
tags:
- payment
- csc
- oauth
- wallet
- bridgepg
- refund
- dtdc
- webhook
generated:
  actor: machine
  name: model-via-update-skill
  date: '2026-08-08'
---

## What this is

Common Service Centre (CSC) Cloud (`csccloud.in`) is a Government of India network of
village-level agents (VLEs). **DTDC** integrates with CSC for two things:

1. **OAuth login** — CSC agents log into DTDC's customer portal with CSC credentials.
2. **Wallet payments (BridgePG)** — customers pay via CSC's encrypted payment gateway.
   The payment result drives consignment activation / cancellation, and cancellations
   trigger refunds.

All CSC endpoints live on the **`CustomerAnalytics`** LoopBack model
(`common/models/customer-analytics-parts/customer-login.js`). The refund *outbound* call
lives in `common/models/task-consignment-class/cancel.js`. Related payment gateway:
[PayU](./payu.md). Carrier context: [DTDC](../carriers/dtdc.md).

> **Accuracy note:** Extracted directly from source as of the documented branch. Where the
> older HLD / deep-dive docs disagreed with the code, the code wins — those differences are
> flagged inline as **"Code vs. old docs"**. Companion engineering docs (not in this KB):
> `csc-integration-hld.md` (architecture) and `csc-integration-technical-deep-dive.md`
> (narrative + byte-level encryption).

## API inventory

### Inbound — endpoints we expose

| # | Method | Path | Handler | Auth | Caller |
|---|--------|------|---------|------|--------|
| I1 | GET  | `/api/CustomerAnalytics/csc-start-auth` | `getCscRedirectionUrl` | Customer session | Frontend (login page) |
| I2 | POST | `/api/CustomerAnalytics/csclogin` | `csclogin` | **None** (pre-login) | Frontend (OAuth callback) |
| I3 | GET  | `/api/CustomerAnalytics/dtdc/getCscPaymentUrl` | `getCscPaymentUrl` | Customer session + `default_access` | Frontend (pay page) |
| I4 | POST | `/api/CustomerAnalytics/csc` | `cscPaymentCallback` | **None** (webhook) | CSC BridgePG server |
| I5 | POST | `/api/CustomerAnalytics/checkCSCRefundStatus` | `checkCSCRefundStatus` | Customer session + `default_access` | Frontend / ops |

### Outbound — calls we make to CSC

| # | Method | URL (from org config) | Called by | Encrypted |
|---|--------|-----------------------|-----------|-----------|
| O1 | POST | `{csc_url}token` | `csclogin` (I2) | No (OAuth form-urlencoded) |
| O2 | GET  | `{csc_url}resource` | `csclogin` (I2) | No (Bearer token) |
| O3 | POST (browser form) | `{pay_url}` (+ timestamp suffix) | prepared by `getCscPaymentUrl` (I3); the **frontend** posts it | Yes (BridgePG) |
| O4 | POST | `{api_url}refund/log` | `refundCscPayment` in `cancel.js` | Yes (BridgePG) |
| O5 | POST | `{api_url}refund/status` | `checkCSCRefundStatus` (I5) | Yes (BridgePG) |

> **No exposed "initiate refund" endpoint.** Refunds are triggered automatically inside the
> consignment-cancel flow (`cancel.js`) when the cancelled consignment belongs to the CSC
> customer and has a successful payment. `checkCSCRefundStatus` (I5) only *reads back* status
> for an already-created refund record. (This corrects the HLD, which listed a
> `ProcessCscRefund` endpoint that does not exist.)

## Inbound APIs (detail)

### I1 — `getCscRedirectionUrl` (build the OAuth authorize URL)

- **Route:** `GET /api/CustomerAnalytics/csc-start-auth` — `customer-login.js:898`, remote method `:2946`.
- **Headers:** `Cache-Control: no-store` forced (`beforeRemote`).
- **Auth:** standard org resolution; no explicit customer auth hook on this method.
- **Accepts:** `req`, `res` only (no body/query params consumed).

**Processing:** reads `csc_config.{csc_url, response_type, clientId}`; builds redirect URI
`CUSTOMER_PORTAL_URL + '/CscIntegration/login'`; generates CSRF `state = uuid.v4()`; persists
`CscAuthToken { state, created_at, status: 'initiated' }`; assembles the authorize URL.

**Response:**
```json
{
  "status": "OK",
  "data": {
    "csc_url": "{csc_url}authorize?response_type={response_type}&client_id={clientId}&redirect_uri={redirect}&state={uuid}",
    "state": "<uuid>"
  }
}
```
**Errors:** none explicit — assumes org config present. Missing `csc_url`/`clientId` produce a
malformed URL rather than a thrown error.

### I2 — `csclogin` (OAuth callback: exchange code, fetch profile, log in)

- **Route:** `POST /api/CustomerAnalytics/csclogin` — `customer-login.js:1317`, remote method `:2924`.
- **Auth:** **none** (user not logged in yet). `Cache-Control: no-store` forced.
- **Body:** `{ "code": "<oauth code from CSC>", "state": "<uuid from I1>" }`.

**Validations (in order):**

| Check | Error |
|---|---|
| `code` and `state` both present | `Code and state are required` |
| `CscAuthToken` for `state` exists, `status === 'initiated'`, age ≤ 600000 ms | `Invalid or expired state` |
| Token exchange (O1) returns `access_token` **and** `expires_in` | `Access token or expiry time not received` |
| Computed `expiryTime > now` | `Invalid expiry time received` |
| Profile (O2) has `User.csc_id` | `User profile not received or invalid` |
| `User.active_status === '1'` | `User profile is not active` |

**Processing:** validate state → **O1** exchange `code` at `{csc_url}token` → **O2** fetch
profile at `{csc_url}resource` → update `CscAuthToken` to
`{ status:'completed', accessToken, expiryTime, user_profile: User }` → look up `CustomerUser`
by `user_code == csc_id`:
- **First login (not found):** resolve `Customer` by `customerId` (org config) → `code`; if
  missing → `CSC Customer ID is not configured properly...`. Create a `CustomerUser`
  (`user_code=csc_id`, random 32-byte password, role `['6']`, `is_subaccount:true`,
  `subAccount=csc_id`) via `CustomerPortal.processCustomerUserCreation`, then re-resolve.
- **Found:** proceed.

Then `CustomerAnalytics.login({ username }, req, res, true)` — the 4th arg `isCscLogin=true`
**bypasses the password check** (`customer-login.js:573`).

> **Code vs. old docs:** lookup is by `user_code == csc_id` (not a `csc_id` column); the code
> stores an unguessable random password and does **not** return a "retry login" error on first
> login as the deep-dive claimed — it creates the user and continues in the same request.

**Response:** the `CustomerAnalytics.login` payload (access token + customer user).

### I3 — `getCscPaymentUrl` (encrypt payment payload, return a form for the browser)

- **Route:** `GET /api/CustomerAnalytics/dtdc/getCscPaymentUrl` — `customer-login.js:939`, remote method `:2971`.
- **Auth:** `authenticateCustomerRemote` + permission `default_access` (`beforeRemote`).
- **Reads:** `req.query.referenceNumber`, `req.query.email`.

**Validations (in order):**

| Check | Error |
|---|---|
| `product_id, product_name, merchant_id, merchant_display_name, public_key, private_key, pay_url, api_key, api_url` set | `Missing required fields in csc payment config: <list>` |
| `referenceNumber` present (query) | `referenceNumber is required` |
| Consignment exists for `{reference_number, organisation_id}` | `Invalid referenceNumber` |
| `extra_details.brim_amount` present | `Amount not found against this referenceNumber` |
| `extra_details.sub_account_id` present (the CSC id) | `CSC ID not found against this referenceNumber` |

**Processing:**
1. `merchant_txn = uuid.v4()`, `merchant_txn_date_time` in `Asia/Kolkata`.
2. `csc_share_amount = (csc_share_amount_percentage/100) * amount` (default 20%).
3. Create `CscPaymentDetails { reference_number, merchant_txn, type:'payment', csc_id, txn_amount, csc_share_amount, status:'initiated', ... }`.
4. Build pipe-delimited `payload` (below), encrypt via `BridgePGService.encryptMessageForWallet(plainString, false)`.
5. `message = "{merchant_id}|{encryptedBlob}"`.
6. `payUrl = buildCscPayUrl(pay_url)` — appends `(YYMMDDHHmmss * 883 + 117)`.
7. Persist `request_body` (plain string) and `pay_url` on the record for debugging.

**Outbound payload fields (pipe-delimited, trailing `|`):** `merchant_id, csc_id, merchant_txn,
merchant_txn_date_time, product_id, product_name, csc_share_amount, txn_amount,
amount_parameter=NA, txn_mode=D (Debit), txn_type=P (Production),
merchant_receipt_no=RCPT{merchant_txn}, pay_to_email, return_url, cancel_url, Currency=INR,
Discount=0, param_1={referenceNumber}, param_2=NA, param_3=NA, param_4=NA`.

- `return_url == cancel_url == SELF_BASE_URL + '/api/CustomerAnalytics/csc'` (the I4 webhook).
  CSC signals success/failure in the encrypted body, not the URL.

**Response:**
```json
{
  "status": "OK",
  "data": {
    "csc_payment_url": "{pay_url}/{timestampSuffix}",
    "form": {
      "action": "{pay_url}",
      "method": "POST",
      "fields": { "message": "{merchant_id}|{BASE64_ENCRYPTED_BLOB}" }
    }
  }
}
```
The **frontend** submits this form to CSC (O3). Shipsy never proxies the payment page.

### I4 — `cscPaymentCallback` (CSC payment webhook; drives consignment lifecycle)

- **Route:** `POST /api/CustomerAnalytics/csc` — `customer-login.js:1072`, remote method `:2991`.
- **Auth:** **none** — external webhook. Org resolved by dedicated middleware (see below).
  Integrity is guaranteed by BridgePG signature verification, not auth.
- **Body:** `{ "bridgeResponseMessage": "<BASE64 BridgePG encrypted blob>" }`.

**Processing & validations:**
1. `bridgeResponseMessage` present → else `Invalid callback data`.
2. `decryptMessageFromWallet(...)` → pipe-delimited string → object via `split('|') / split('=')`.
   Empty object → `Invalid callback data`.
3. `status = txn_status_message.toLowerCase() === 'success' ? 'success' : 'failed'`.
4. Find `CscPaymentDetails { merchant_txn }`, update `{ status, payment_response_data, et_response }`,
   read its `reference_number`. Missing → `Reference number not found for transaction - {merchant_txn}`.
5. Open `Consignment` transaction (`READ_COMMITTED`, 30 s):
   - `txn_status_message` present → else `Transaction status not found in callback data`.
   - Load consignment `{organisation_id, reference_number}` → else `Consignment not found against reference number`.
   - **Success path:** only if `booking_status === 'synced'`, call
     `automatedPRSHelper.handleInstantPRS(..., source:'csc_payment', createSinglePickupTask:false)`.
   - **Failure path:** `TaskConsignment` (`source:'csc_payment_callback'`) →
     `initializeConsignmentForStatusChange` → `markConsignmentAsCancel({ cancelReason:'OOT',
     cancelReasonCode:'Others', cancelReasonSource:'CSC_PAYMENT_CALLBACK', userType:'internal' })`.
     Builds `errorMessage` from `error_code` / `error_message`.
   - Any error → rollback, set status `failed`, rethrow. Otherwise commit.

**Response:** always an **HTTP 302 redirect** (never 4xx/5xx to CSC — the caller is a browser
mid-form-submit). Target:
```
{CUSTOMER_PORTAL_URL}/csc-payment-callback?params={urlencoded JSON}
```
where JSON is `{ referenceNumber, status, error }` on the happy path, or
`{ error, status:'failed', referenceNumber }` in the outer catch.

### I5 — `checkCSCRefundStatus` (poll refund status)

- **Route:** `POST /api/CustomerAnalytics/checkCSCRefundStatus` — `customer-login.js:1215`, remote method `:3016`.
- **Auth:** `authenticateCustomerRemote` + `default_access`.
- **Body:** `{ "reference_number": "<consignment ref>" }`.

**Validations:**

| Check | Error |
|---|---|
| `reference_number` present | `reference_number is required` |
| `CscPaymentDetails { reference_number, type:'refund' }` exists | `No refund record found against this reference_number` |
| `merchant_txn` and `refund_response_data.refund_reference` both present | `Refund transaction details are missing. Cannot proceed.` |
| Outbound (O5) `response_status === 'Success'` | `Refund API call failed` / API error message |
| Decrypted `refund_status === 'Success'` | `Refund failed` |

**Processing:** builds pipe payload `{merchant_id, refund_reference, csc_txn (= csc_id), merchant_txn}`,
encrypts, calls **O5**, decrypts response.

**Response:**
```json
{ "status": "OK", "data": { "decryptedObject": { "refund_status": "Success", "...": "..." } } }
```

## Outbound APIs (detail)

### O1 — CSC OAuth token exchange
- **Called by:** I2, via `axios`. `POST {csc_url}token`, `Content-Type: application/x-www-form-urlencoded`.
- **Body (URLSearchParams):** `grant_type=authorization_code`, `code`,
  `redirect_uri={portal}/CscIntegration/login`, `client_id={clientId}`, `client_secret={clientIdSecretEncrypted}`.
- **Expected:** `{ access_token, expires_in }`. **Logging:** `logToApplicationLogger(type:'fetchCscToken', ...)`.
- **On failure:** `Failed to exchange code for access token`.

### O2 — CSC user resource (profile)
- **Called by:** I2, via `request-promise` (`rp`), `timeout: 15000`, `json:true`.
- `GET {csc_url}resource`, header `Authorization: Bearer {access_token}`.
- **Expected:** `{ User: { csc_id, name, email, phone, state_code, active_status, ... } }`.
- **Logging:** `type:'cscResource'`. **On failure:** `Failed to fetch user profile`.

### O3 — CSC BridgePG payment (browser-driven form POST)
- **Prepared by:** I3; **actually sent by the frontend**, not the backend.
- `POST {pay_url}` with form field `message = "{merchant_id}|{encryptedBlob}"`.
- **Response handling:** none directly — CSC later calls the I4 webhook.

### O4 — CSC BridgePG refund (`refund/log`)
- **Called by:** `refundCscPayment` in `cancel.js:449`, triggered from the consignment cancel flow
  (`cancel.js:955`) when `customerId === cscCustomerId` **and** the payment record status is `success`.
- `POST {api_url}refund/log`, headers `Content-Type: application/json`, `api-key: {api_key}`,
  `version: {version}`. Body `{ merchant_id, request_data: encryptedBlob }`. `timeout: 15000`.
- **Retry:** `retryRequest(params, 3, 1000)` — 3 attempts, 1 s apart, via `axios`.
- **Refund request payload (pipe-delimited)** — built from stored `payment_response_data`, coded fields:

  | Field | Default | Meaning |
  |---|---|---|
  | `merchant_txn_param` | `N` | `N` = full refund |
  | `merchant_txn_status` | `S` | `S` Success / `F` Failed / `P` Pending |
  | `refund_deduction` | `1` | `1` deduct fees / `0` no |
  | `refund_mode` | `F` | `F` Full / `P` Partial |
  | `refund_type` | `R` | `R` Refund / `C` Chargeback |
  | `refund_trigger` | `M` | `M` Merchant / `C` Customer |
  | `refund_reason` | `unable to deliver service` | free text |

- **Success criteria:** HTTP `response.response_status === 'Success'`, then decrypt `response.response_data`;
  decrypted `refund_status === 'success'` (case-insensitive).
- **Persistence:** `CscPaymentDetails.upsertWithWhere({ type:'refund', reference_number }, ...)` with
  `status` `initiated`→`success`/`failed`, `refund_response_data`, `error_message`.
- **Logging:** `type:'cscRefundLog'`. **Failure errors:** `No successful payment found for this consignment`,
  the API message, or `Refund failed`.

### O5 — CSC BridgePG refund status (`refund/status`)
- **Called by:** I5, via `axios`, `timeout: 15000`. `POST {api_url}refund/status`, same headers as O4,
  body `{ merchant_id, request_data: encryptedBlob }`.
- **Success criteria:** `response_status === 'Success'`, decrypt `response_data`, decrypted `refund_status === 'Success'`.
- **No retry** (single `axios` call; I5 is a poll).

## Webhook org-resolution middleware

Registered in `server/server.js:338`, **before** the generic middleware:
```js
app.use(/^\/+api\/+CustomerAnalytics\/+csc\/*$/i, getOrganisation.organisationForCNCAPIs);
```
`organisationForCNCAPIs` (`server/middleware/get-organisation.js:238`) **hardcodes**
`organisationPrettyName = 'dtdc'` → resolves via `prettyNameToOrganisationIdMap` → sets
`req.headers['organisation-id']` and calls `setOrganisation`. Unknown org → `Organisation not found`.

> **Code vs. old docs:** the org name is **hardcoded to `dtdc`**, not parsed from the URL path
> (`urlKeys[3]`). The live route is `/csc`, not `/dtdc/cscPaymentCallback`.

## Encryption (BridgePGService)

`lib/encryption/bridgePg.js`. Hybrid scheme, per message:
- **Sign** payload (SHA-256 / RSA) → append `checksum=<b64 sig>`.
- **AES-256-CBC** encrypt with a random 32-char key; **fixed IV** `0000000000000000`; **manual PKCS#7**
  padding (`setAutoPadding(false)`).
- **RSA-OAEP** wrap the AES key.
- **Wire format:** `base64( [RSA key (128 B)] ++ [AES ciphertext] )`.
- **Outbound:** `encryptMessageForWallet(msg, urlEncode)` — callers pass `false`.
- **Inbound:** `decryptMessageFromWallet(blob)` — splits at byte 128, RSA-decrypts key, AES-decrypts,
  verifies signature; returns the message.

See the companion `csc-integration-technical-deep-dive.md` (Part 3) for byte-level detail.

## Data models

- **`CscAuthToken`** (`csc-auth-token.json`, Mongo, `PersistedModel`, TimeStamp) — required: `state`,
  `created_at`, `status` (default `initiated`). Runtime-written: `accessToken`, `expiryTime`, `user_profile`.
- **`CscPaymentDetails`** (`csc-payment-details.json`, Mongo, `PersistedModel`, TimeStamp) — required:
  `merchant_txn`, `reference_number`, `created_at`, `status` (default `initiated`); plus
  `payment_response_data`, `refund_response_data` objects. Runtime fields: `type` (`payment`|`refund`),
  `csc_id`, `txn_amount`, `csc_share_amount`, `merchant_txn_date_time`, `request_body`, `pay_url`,
  `encrypted_payment_response`, `refund_reference`, `error_message`.

Both registered against `mongo` in `server/model-config.json` (`:1380`, `:1384`), `public: false`.

**Read-only consumers of `CscPaymentDetails`** (part of the flow, not APIs): `consignment.js:9634`,
`reverse-pickup-consignment-api.js:857`, `pickup-manifest-api.js:240`, `consignment-booking-helper.js:73`,
`automated-prs-helper.js:537`, `cancel.js:951`.

## Configuration (`org_config.csc_config`)

- **Login:** `csc_url`, `response_type`, `clientId`, `clientIdSecretEncrypted`, `customerId` (internal
  Customer id new CSC users attach to), `csc_share_amount_percentage` (default 20).
- **Payment (`csc_config.csc_payment_config`):** `product_id`, `product_name`, `merchant_id`,
  `merchant_display_name`, `public_key`, `private_key`, `pay_url`, `api_url`, `api_key`, `version` — all
  required by I3's validator (`merchant_display_name` **is** in the required set).
- Also uses app-level `CUSTOMER_PORTAL_URL` and `SELF_BASE_URL`.

## Call graph

```
Login:    Frontend ──I1 /csc-start-auth──▶ backend (state saved)
          Frontend ──▶ CSC authorize ──▶ redirect back with code+state
          Frontend ──I2 /csclogin──▶ backend ──O1 token──▶ CSC
                                              ──O2 resource──▶ CSC ──▶ login

Payment:  Frontend ──I3 /dtdc/getCscPaymentUrl──▶ backend (record + encrypted form)
          Frontend ──O3 form POST──▶ CSC pay page ──▶ user pays
          CSC ──I4 POST /csc (webhook)──▶ backend ──▶ PRS (success) | cancel (failure)
                                                    └─▶ 302 redirect to portal

Refund:   Cancel flow (cancel.js) ──O4 refund/log──▶ CSC  (auto, on CSC-customer cancel)
          Frontend ──I5 /checkCSCRefundStatus──▶ backend ──O5 refund/status──▶ CSC
```

## Gotchas

- **I2, I4 are unauthenticated by design** — I2 runs pre-login; I4 is an external webhook whose
  integrity rests entirely on BridgePG signature verification, not on any auth hook.
- **Fixed IV in BridgePG** (`0000000000000000`) with manual PKCS#7 padding — noted for security review.
- **I4 always returns 302**, even on failure, because the caller is a browser mid-form-submit; the
  real outcome is in the `params` JSON on the redirect URL.
- **Payment success only proceeds if `booking_status === 'synced'`** — otherwise instant-PRS is skipped.
- **Refunds are implicit** — there is no initiate-refund endpoint; cancellation of a CSC-customer
  consignment with a successful payment triggers O4 automatically.

## Related

- [PayU (PayUMoney)](./payu.md) — other payment gateway.
- [DTDC](../carriers/dtdc.md) — the carrier that owns this CSC integration.

## Provenance

> Drafted from a supplied, code-grounded engineering reference (full repo scan). **Unverified** —
> there is no `verified` block. A human must confirm the routes, coded refund values, config keys,
> and the BridgePG wire format against the cited sources and add verification (`actor: human`) on
> merge to promote this to `stable`.
