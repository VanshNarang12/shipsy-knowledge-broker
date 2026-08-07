---
type: Integration
title: DTDC
description: DTDC courier integration — booking (CTBS/FirstMile), rating, labels, tracking, EDD, sync, e-wallet, branch-cash and Kafka.
owner: carrier-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from a code sweep of seven repos. UNVERIFIED — hosts/paths cited from code; some are staging/demo values.
sources:
  - online-booking-backend/app/lib/DTDC-integration.js (and V2/-DP/-CPDP/-int/-int-DP variants)
  - online-booking-backend/config_source/config.prod.json
  - online-booking-backend/app/lib/external-integrations/dtdc/ (edd.js, ctbs-label-print-update.js)
  - online-booking-backend/app/api/internationalBooking/KYCAvailability.js
  - alpha-online-booking-backend-v2/src/externalUrls/strategies/default/dao/service/ExternalUrlStrategy.ts
  - alpha-online-booking-backend-v2/src/external/strategies/default/dao/service/ExternalStrategy.ts
  - alpha-online-booking-backend-v2/config.json
  - alpha-projectx/server/application-config.js (DTDC endpoint block)
  - alpha-projectx/common/domain-models/external-services/dtdc-wallet/index.js
  - alpha-projectx/common/domain-models/fdm-ctbs-sync/fdm-ctbs-sync.js
  - alpha-download-handler/src/bulk-label-handler/consignment-routing-label-handler/consignment-routing-label-handler-dtdc.ts
  - alpha-consignment-label/app/api/printEpod.js
  - alpha-scripts/series-exhaustion-requests-emails/main.js
  - kafka-service/config.json
repos: [online-booking-backend, alpha-online-booking-backend-v2, alpha-projectx, alpha-download-handler, alpha-consignment-label, alpha-scripts, kafka-service]
tags: [carrier, dtdc, ctbs, booking, tracking, labels, edd, ewallet]
---

## What this is

DTDC is Shipsy's deepest carrier integration, spanning booking, rating, label generation, tracking,
EDD/REDD, operational sync (pickup, TMS, manifest), branch cash, an e-wallet, HSN/SRF/sticker
validation, and Kafka event exchange. It appears across seven repos.

**CTBS is DTDC's own platform** (its booking/tracking backend) — not a separate provider. "CTBS",
"SmartTrack", "FirstMile" and "FirstMile API" are all names for DTDC-hosted systems.

> **Two caveats that matter when reading this:**
> 1. **DTDC is also the hosting customer/tenant** for several of these repos, so some "external"
>    calls are to DTDC infrastructure that DTDC itself operates.
> 2. **DTDC-hosted vs Shipsy-hosted.** Some calls go to Shipsy gateways that *front* DTDC
>    (`api.shipsy.in:42043/devgw`, `*.shipsy.io`). Those are listed as Shipsy-fronted below and are
>    not DTDC-owned hosts.

## Hosts & environments

Most checked-in config is **staging/demo**; prod deployments use the same config keys with prod
hosts. Do not treat the hosts below as production endpoints without checking the deployment config.

| Host | Role | Env |
|---|---|---|
| `https://firstmileapi.dtdc.com/dtdc-api` | Booking / rating / KYC (FirstMile API) | prod |
| `https://dtdcstagingapi.dtdc.com` , `https://dtdcstgapi.dtdc.com` | Booking / SmartTrack / EDD / rates / sync | staging |
| `ctbsplusapi.dtdc.com` | CTBS (used as a `Host:` header value) | — |
| `https://devgw.dtdc.com:8443` | Customer-portal tracking + HSN search | staging |
| `http://dtdcstagingapi.dtdc.com/smarttrackapi` | SmartTrack status/TMS/branch-cash | staging |
| `https://ewallet-qa.dtdc.com` , `https://walletuat.dtdc.com/shipsy-dtdcwallet-api-uat` | e-Wallet | qa/uat |
| `https://intrauat.dtdc.co.in/srfmodule` | SRF validation | uat |
| `https://testapi.dtdc.com` , `http://bodb.dtdc.com` | Routing/shipping label PDFs | staging / prod |
| `http://ctbsplusreporttest.dtdc.com` | Single routing-label info | staging |
| `http://eddapp-staging-api.dtdc.com:8080/firstmile-stationary` | Stationery store request | staging |
| `http://dtdc.southeastasia.cloudapp.azure.com/DTDC_Test` | LTL office masters | staging |
| `k-connect-shipsydev.dtdc.com:9092` , `*.dtdcdwh.*.kafka.ap-south-1.amazonaws.com:9092` | Kafka brokers (DTDC-hosted + DTDC's MSK) | dev/prod |
| `https://vault.dtdc.com:8200` | HashiCorp Vault — **deploy-time only**, not an app endpoint | — |
| Shipsy-fronted: `http://api.shipsy.in:42043/devgw` , `.../rate/express/DEXDPCP` | Gateways in front of DTDC (tracking, rates) | — |

## Authentication

- **CTBS auth-token flow (booking):** `getDTCAuthenticationKey()` does a `GET` to the authenticate
  endpoint with username/password **in the query string**, then `getCTBSAuthToken()` strips a
  `<String>…</String>` wrapper to get the reusable token
  (`online-booking-backend/app/lib/DTDC-integration.js:33-44,97-109`). In current code the live
  `getCTBSAuthToken` call is commented out and the token is read from a **DB config**
  (`dashboardConfig.dtdcIntegrationAuthToken`, with per-booking-type tokens under
  `dashboardConfig.CTBSAuthToken.*`). The token is then either injected into the booking payload at
  `hdr.accessToken` or sent as a `token` header.
- **Tracking / HSN / landing-cost / e-wallet** each have their own `authenticate` → `accessToken`
  step, cached and reused (see the respective sections below).
- **Where credentials live:** in `dashboardConfig` (DB, not in the repos), in org-level config, and
  — problematically — **hardcoded in checked-in config** (see the security note at the end).
- Some booking calls are routed through a **Shipsy proxy server** (`util.requestPromiseV2`) using an
  `api_key` (`dashboardConfig.proxyServerApiKey`) + `http_method`, rather than calling DTDC directly.

## Endpoints — Booking (CTBS / FirstMile)

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/dtdc-api/intlapi/splcustomer/authenticate` (authenticate/login) | GET | user/pass in query string | DTDC-integration.js:33-44 |
| `/dtdc-api/api/custOrder/addOrder` (domestic + fast-eForward booking) | POST | token in `hdr.accessToken`; via proxy | DTDC-integration.js:1063-1075 |
| `/dtdc-api/api/custOrder/editOrder` | PUT | token in payload | DTDC-integration.js:1078-1090 |
| `/dtdc-api/api/custOrder/cancelOrder` | POST | `token` header; direct call | DTDC-integration.js:1093-1111 |
| `/dtdc-api/api/custOrder/getConsgStatus` (edit/cancel status) | GET (qs) | `token` header | DTDC-integration.js:1158-1174 |
| consignment-number validation (`…/smarttrackapi/consgNumberValidate`, DB-driven URL) | POST | via proxy `api_key` | DTDC-integration.js:955-969 |
| `/dtdc-api/api/custOrder/employee/<code>` (employee-code verification) | GET | `X-Acess-Token` header (sic) | DTDC-integration.js:504-509 |
| `/dtdc-api/api/custOrder/createDPIntlBookingOrder` , `…/editDPIntlBookingOrder` | POST | token in payload; via proxy | DTDC-int-integration-DP.js:1003-1026 |
| `/dtdc-api/api/booking/efrEbrIntlEcomOrder` (intl PUDO / EFR-EBR) | POST | token in payload | DTDC-int-integration.js:41-44 |
| `/dtdc-api/api/custOrder/addDPBookingOrder` (business/DP booking) | POST | token in payload; via proxy | DTDC-integration-DP.js:494-496 |
| `/dtdc-api/api/custOrder/appBookingOrder` , `…/editAppBookingOrder` (CPDP app) | POST/PUT | token in payload; via proxy | DTDC-integration-CPDP.js:1005-1019 |
| `/dtdc-api/api/kyc/getKycDetails` | POST | hardcoded token literal in body ⚠ | KYCAvailability.js:25 |
| validate secure-pouch number | POST | — | DTDC-integration.js:1017-1038 (config key undefined — ambiguous) |

Note: in obbV2, actual booking/cancel is delegated back to obbV1 (`getObbV1Url()`), so the true
booking calls are the obbV1 ones above.

## Endpoints — Rating

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `…/dtdc-api/api/rates/getIntlBRIMRates` (C&C intl rate) | POST | `X-access-token` header | obbV2 ExternalStrategy.ts:615 |
| `…/dtdc-rate-service/api/rates/getIntlBRIMRatesV2` | POST | `Authorization` (JWT) + `X-API-VERSION:1` | obbV2 ExternalStrategy.ts:673 |
| `…api/rates/getIntlRates` (alt intl rate) | POST | — | obbV2 ExternalUrlStrategy.ts:288 (⚠ missing `/` in assembled URL — latent bug) |
| `http://api.shipsy.in:42043/rate/express/DEXDPCP` (domestic rate; **Shipsy-fronted**) | POST | `Basic` key header | obbV2 ExternalStrategy.ts:570 |
| RAC international rate (`RACRateUrl`, config-only) | POST | `X-Access-token` header | getRacPrice.js:94-116 |
| international landing cost (auth + rate; config not in repo) | POST | `Authorization` token + `X-API-VERSION` | obbV2 ExternalStrategy.ts:1296-1314 |

## Endpoints — Labels

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/routing-label/nondox/with/address/{4x3,4x4,4x6}/pdf` (routing/shipping label PDF) | POST | none (Accept headers only) | download-handler consignment-routing-label-handler-dtdc.ts:144-160; obbV1 routing-label.js; obbV2 DTDCPrintLabelStrategy.ts:2145 |
| `/routing-label/routing/routinglabelInfo/bulk` (bulk routing label) | POST | — | obbV2 DTDCPrintLabelStrategy.ts:1184 |
| `http://ctbsplusreporttest.dtdc.com/ctbs-utility/label/getBookingRoutingLabelInfoApi/…` | GET | — | obbV2 DTDCPrintLabelStrategy.ts:1811 |
| `/api/rlp/update-status` (CTBS "label printed" status) | POST | `ctbsLabelPrintUpdateHeader` | obbV2 ConsigmentStrategy.ts:7491; obbV1 ctbs-label-print-update.js:15 |
| LTL velocity routing labels (Azure `dtdc-services-ops-beta.azurewebsites.net`) | — | — | obbV2 DTDCPrintLabelStrategy.ts:1119,1153 |

## Endpoints — Tracking

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/trackingservice/integration/apis/auth/authenticate` (customer-portal auth) | POST | `{userCode, appId}` → accessToken | projectx fetchAuthToken.js:58 |
| `/custportaltrackingservice/integration/apis/customer/report` (consignment list) | POST | `Authorization: <token>` | projectx fetchConsignments.js:37 |
| `…/customer/downloadReport` (create async dump) | POST | `Authorization: <token>` | projectx createDownloadRequest.js:43 |
| `…/customer/reportStatus` (poll dump status) | POST | `Authorization: <token>` | projectx fetchDownloadRequests.js:9 |
| SmartTrack waybill tracking auth + single/multi CN (`TRACKING_SERVICE.*`, config not in repo) | POST | `Authorization: <token>` | projectx fetchWaybillTracking.js |
| `/dtdc-tracking-api/dtdc-api/rest/JSONCnTrk/getTrackDetails` | POST | `Cookie: JSESSIONID` + `X-Access-token` | projectx customer-portal-parts/dtdc-integration.js:14 |
| tracking-modernization "pull*" suite (13 endpoints: address, booking, masters, dim-items, docs-images, rate, comms, single-cn, ticket-history, history, weight, + alert emailme/notifyme) — **Shipsy-fronted** `api.shipsy.in:42043/devgw` | POST | bearer accessToken | obbV2 ExternalStrategy.ts:1182-1219 |

## Endpoints — EDD / REDD

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/edd-api/api/edd/v1/getProductWiseEdd?key=<key>` | POST | `X-Apigateway-Api-Userinfo` header | obbV1 edd.js:97; obbV2 ExternalStrategy.ts:917 |
| `/edd-api/api/edd/v1/getEdd` (`edd_config.get_redd_config`, config-only) | — | `Basic` auth | projectx application-config.js:951 — no call site found |
| `/dtdc-api/api/redd/updateReddInfo` (`update_redd_config`, config-only) | — | `accessToken` header | projectx application-config.js:956 — no call site found |

## Endpoints — Operational sync (status, TMS, pickup, manifest)

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/smarttrackapi/shipsyToDtdc` (delivery/POD/COD status push) | POST | none set in code | projectx send-status-update.js:124 |
| `/smarttrackapi/shipsyToDtdc2448` (outstation delivery sync) | POST | `X-Access-Token` header | projectx outstation-sync.js:17 |
| `/smarttrackapi/createReceiveDispatch` (TMS CD-out & CD-in) | POST | `x-access-token` header | projectx dtdc-tms-integration-handler.js:243,334 |
| `/smarttrackapi/api/getBookingDetailsByCN?consgNumber=…` (TMS fetch by CN) | GET | `x-access-token` header | projectx dtdc-tms-integration-handler.js:651 |
| `/smarttrackapi/api/franchisee/sync_events` (FDM franchisee manifest sync) | POST | `X-Access-token` header | projectx fdm-ctbs-sync.js:135 |
| `/dtdc-api/api/pickup/pickupEvent` (forward + reverse pickup sync) | POST | `X-Access-Token` header | projectx booking-handler.js:610-619,971 |
| `/dtdc-api/api/pickup/pickupCancelEvent` (pickup cancellation sync) | POST | `X-Access-Token` header | projectx booking-handler.js:1025 |
| `/dtdc-api/api/custOrder/generateIntlRoutingLabel/<ref>` (cross-border label) | GET | `X-Access-Token` header | projectx cross-border-label.js:26 |
| `/api/sr/v1/createstorerequest` (stationery store request on series exhaustion) | POST | `X-Apigateway-Api-Userinfo` token | alpha-scripts series-exhaustion…/main.js:266 |
| ADM pickup billing sync (`admPickupBilling`, DB-driven) | (config) | `headers` from config | obbV1 DTDC-integration-ADM.js:5-24 |
| `/smarttrackapi/shipsy/createOFD` (`ofdUrl`, config-only) | — | `ofdAuthToken` | projectx application-config.js:918 — no call site found |

## Endpoints — Branch cash

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/smarttrackapi/api/branchwallet/createBMTransaction` | POST | `X-Access-token` header | projectx branch-cash-tracking/dtdc-integrations.js:45 |
| `/smarttrackapi/branch/bulk/adjustOutstandingDetails` | POST | `X-Access-token` + `appKey` | projectx branch-cash-tracking/dtdc-integrations.js:179 |

## Endpoints — e-Wallet (`ewallet-qa.dtdc.com`)

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/dtdc/wallet/oauth/token` (client-credentials) | POST | `Authorization: Basic <user:pass>` | projectx dtdc-wallet/index.js:24 |
| `/dtdc/wallet/walletService/v1/getBalance` | POST | `Bearer` + `x-api-key` | projectx dtdc-wallet/index.js:68 |
| `/dtdc/wallet/walletService/v1/debit` | POST | `Bearer` + `x-api-key` | projectx dtdc-wallet/index.js:127 |
| `/dtdc/wallet/walletStatement/v1/getLiveStatement` | POST | `Bearer` + `x-api-key` | projectx dtdc-wallet/index.js:186 |
| `…/outstanding-transactions/weight-missmatch` (`walletuat.dtdc.com`) | POST | `X-APP-TOKEN` header | projectx dtdc-wallet/index.js:226 |

## Endpoints — Validation / masters / inventory

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `/srfmodule/api/srf_validation.asp` (SRF validation) | POST | `Authorization: Basic …` | obbV2 ExternalStrategy.ts:863 |
| `/dtdc-api/api/sticker/stickerValidation` | POST | `Authorization` token | projectx riderapp unification utils.js:100 |
| pincode serviceability (`DTDC_PINCODE_SERVICEABILITY`, config not in repo) | POST | none set | projectx customer-portal-parts/dtdc-integration.js:66 |
| HSN token `/api/auth/generate-token` + search `/api/API/search` (`devgw.dtdc.com:8443`) | POST/GET | `Authorization: <accessToken>` | obbV2 ExternalStrategy.ts:1339-1384 |
| `/mastersdata/officeMasters/get` (LTL office masters, Azure host) | GET | user/pass config | projectx ltl-integrations.js:13 |
| CTBS reference validation / next-in-series / stock-as-a-service (configs not in repo) | POST | `Authorization` / `X-Apigateway-Api-Userinfo` | obbV2 ExternalStrategy.ts:1420,1492,1588 |

## Kafka (DTDC-hosted brokers)

Brokers `k-connect-shipsydev.dtdc.com:9092` and DTDC's AWS MSK cluster
`b-{1,2}.dtdcdwh.0nx777.c4.kafka.ap-south-1.amazonaws.com:9092` (`kafka-service/config.json:4-14`).

- **Consumes:** `Produce_S3`, `Produce_PresignedURL`.
- **Produces:** `Weight_MIS`, `Customer_Portal_DReport`.
- Auth: static broker list in config, or SASL/IAM when an `awsKafka` block is present.

## Outbound webhooks

- **Settlement webhook** — Shipsy sends COD/settlement status **to a customer-configured URL** (org
  config `dtdc_settlement_webhook_config` → `{url, auth_token, retry_count, retry_delay}`), enqueued
  by `lib/dtdc-settlement-webhook-helper.js:34` and sent by `dtdc-settlement-webhook-request.js:12`
  with a custom `auth_token` header. The destination is **not** a `dtdc.com` host — it is whatever
  the org configures.

## DRS / POD images (ePOD)

- **DRS/POD image fetch** — `POST` to org-config `dtdcDrsUrl` with `{ConNo}`, returning
  `imageDRS`/`imagePOD` merged into the ePOD PDF. Auth: `ApiKey` + `Authorization` token +
  `TokenAuthenticationID` + a sticky-session `Cookie`
  (`alpha-consignment-label/app/api/printEpod.js:165-172`).
- **DRS/POD OAuth token** — `POST` to org-config `generateTokenUrl` with `{clientId, clientSecret}`,
  token cached in Redis (`getAccessToken.js:32`). The concrete DTDC host lives in external org
  config, not the repo.

## Not yet documented / ambiguous

Config keys that hold a URL but had **no calling code found**, or whose value lives in the DB /
org-config (not in the repos), so the concrete host/behaviour is unverified:

- `DTDC_SMART_TRACK_URL`, `DTDC_BIKER_API_*`, `edd_config.get_redd_config`/`update_redd_config`,
  `pickup_event_client_sync_details.ofdUrl`, the `consignment_status_update_webhook_handlers[]`
  entries (TWOFACTORWEBHOOK / WEBEXSTATUSUPDATE / DTDCKYCGETONLINE — dispatched generically).
- obbV1 DB-driven values: `consgNoValidationAPIUrl`, all `dashboardConfig.*` tokens/URLs,
  `dtdcRoutingLabelUrl`, `ctbsLabelPrintUpdateUrl`, `eddConfig.*`, `admPickupBilling.*`.
- obbV1 keys referenced but absent from config: `validateSecurePouchURL*`, `RACRateUrl`,
  `dtdcSmartAppStationaryApiConfig.*`, packing-material URL.
- obbV2 keys consumed but not in checked-in config: `internationalLandingCost`,
  `validateReferenceCtbsConfig`, `dtdcNextInSeriesConfig`, `dtdcStockAsServiceConfig`,
  `TRACKING_SERVICE.*`, `DTDC_PINCODE_SERVICEABILITY`.

Request/response schemas, field mappings, idempotency and retry behaviour are **not** captured —
confirm against the cited files.

## Security note (act on this regardless of the KB)

The sweep found **hardcoded DTDC credentials committed to the repos** — e.g. username/password in
authenticate query strings in `online-booking-backend/config_source/config.prod.json`, access
tokens in that file and in `alpha-projectx/server/application-config.js`, and a token literal in
`online-booking-backend/app/api/internationalBooking/KYCAvailability.js`. Values are deliberately
**not reproduced here** (KB rule: reference where a secret lives, never its value). These should be
**rotated**, not just removed — anything committed stays in git history.

## Provenance

> Drafted by a model from code evidence across seven repos. **Unverified** — there is no `verified`
> block. Hosts shown are largely staging/demo; production hosts use the same config keys. A human
> (carrier-integrations) must confirm against the cited sources — especially prod hosts, auth, and
> the ambiguous keys above — and add verification (`actor: human`) on merge to promote to `stable`.
