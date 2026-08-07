---
type: Integration
title: Aramex
description: Aramex integration — customs/KYC seller onboarding (seller-profile-service) and shipment tracking (projectx).
owner: carrier-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from a code sweep of seller-profile-service + alpha-projectx. UNVERIFIED.
sources:
  - seller-profile-service/src/vendorsync/vendorsync.service.ts (handleAramexVendorSync)
  - seller-profile-service/src/vendorsync/constants.ts (customer/bank/doc-type mappings)
  - seller-profile-service/configs/application-config.json (ARAMEX_VENDOR_SYNC_INTEGRATION_CONFIG)
  - alpha-projectx/common/models/riderapp-parts/unification-part/utils.js (validateCRNExternal, validateStickerExternal)
  - alpha-projectx/server/application-config.js (ARAMEX_TRACKING_URL, ARAMEX_CLIENT_INFO, ARAMEX_STICKER_VALIDATION_URL)
repos: [seller-profile-service, alpha-projectx]
tags: [carrier, customs, aramex, tracking, kyc]
---

## What this is

Aramex is used for **two unrelated purposes** across two services:

1. **Customs / KYC seller onboarding** (seller-profile-service) — registers a seller (consignee)
   with Aramex's Saudi customs KYC system, pushing KYC documents, bank/AD-code details and an
   authorization letter.
2. **Shipment tracking as a carrier** (alpha-projectx) — validates a CRN/sticker number against
   Aramex's live tracking during consignment creation.

> **Important naming trap:** a third config key, `ARAMEX_STICKER_VALIDATION_URL`, is named "ARAMEX"
> but actually points at a **DTDC** host (`dtdcstagingapi.dtdc.com`). It is documented in
> [DTDC](./dtdc.md) (sticker validation), not here. The credentials in these configs are also
> DTDC-branded, indicating these are DTDC-tenant deployments.

## Hosts & environments

| Host | Role | Owner |
|---|---|---|
| `https://customs.in.aramex.net` | Customs/KYC seller onboarding | Aramex |
| `https://ws.aramex.net` | Shipment tracking (Shipping API V2, JSON) | Aramex |
| `https://dtdcstagingapi.dtdc.com` (via `ARAMEX_STICKER_VALIDATION_URL`) | Sticker validation | **DTDC** — see [DTDC](./dtdc.md) |

## Authentication

- **Customs/KYC:** OAuth password-grant. A token call (`grant_type=password`, username/password in
  a form-urlencoded body) returns an `access_token`, then used as `Authorization: Bearer <token>`
  on the save-consignee call.
- **Tracking:** no header token — credentials travel in the JSON body as a `ClientInfo` object
  (`UserName`, `Password`, `Version`, `AccountNumber`, `AccountPin`, `AccountEntity`,
  `AccountCountryCode`, `Source`), Aramex's REST/JSON flavour of their SOAP Shipping API.
- **Where credentials live:** config (`ARAMEX_VENDOR_SYNC_INTEGRATION_CONFIG` in
  seller-profile-service; `ARAMEX_CLIENT_INFO` in projectx) — **hardcoded in the repos** (see the
  security note). Values are not reproduced here.

## Endpoints

| Endpoint | Method | Auth | Source |
|---|---|---|---|
| `https://customs.in.aramex.net/SellerKYCAPI_V1/KYCStatusToken` (auth token) | POST | form body `username`/`password`/`grant_type=password` → `access_token` | seller-profile-service vendorsync.service.ts:122-153 |
| `https://customs.in.aramex.net/SellerKYCAPI_V1/api/KYC/SaveConsigneeMaster` (register seller/consignee) | POST | `Authorization: Bearer <token>` | seller-profile-service vendorsync.service.ts:305-459 |
| `https://ws.aramex.net/ShippingAPI.V2/Tracking/Service_1_0.svc/json/TrackShipments` (shipment tracking) | POST | `ClientInfo` credentials in JSON body | alpha-projectx utils.js:204-255 |

## Request / response shapes (as observed)

- **SaveConsigneeMaster** (JSON body): `AccountNumber`, `SellerCode`, `SellerName`, `MobileNo`,
  `EmailId`, `CustomerType` (via `ARAMEX_CUSTOMER_TYPE_MAPPING`), `ADCode`, `GovtOrNonGovt` (via
  `ARAMEX_BANK_TYPE_MAPPING`), `BankName`, `BankAccountNo`, `ADCodeFileAttachement` (base64),
  `KYCDocuments[]` (`{DocName, FileExt, DocType, DocNumber, FileAttachment}`, `DocType` via
  `ARAMEX_DOCUMENT_TYPE_MAPPING`), `IsAddressChange`, `AddressProofDocuments[]`,
  `AuthorizationLetter` (base64). Response: `{result, message, errorlist[]}`. Mappings in
  `seller-profile-service/src/vendorsync/constants.ts:4-25`.
- **TrackShipments** (JSON body): `{ ClientInfo, GetLastTrackingUpdateOnly: true, Shipments: [stickerNumber] }`.
  Response read as `TrackingResults[0].Value[0].WaybillNumber`. Used inside `validateCRNExternal`
  → `validateStickerNumberHelper` (utils.js:359) to verify a CRN before allowing softdata creation.

## Dispatch / registration

- Customs sync is registered under `VENDOR.ARAMEX` (`= 'aramex'`,
  seller-profile-service/src/document/constants.ts:52); gating in `validateAramexVendorSync`.
- The three `seller-profile-service` variants (`seller-profile-service`, `-1`, `-2`) are
  **functionally identical** for Aramex (`constants.ts` is byte-identical); only line numbers differ.
  `configs/application-config.json` exists only in the main repo.

## Not yet documented

- Exact request/response field semantics beyond the above, error handling, retry/idempotency, and
  the tracking response schema past `WaybillNumber` are not captured. Confirm against the cited files.

## Security note (act on this regardless of the KB)

Hardcoded, real-looking credentials are committed:
- `seller-profile-service/configs/application-config.json:67-68` — Aramex customs KYC
  `USERNAME` / `PASSWORD`.
- `alpha-projectx/server/application-config.js:62-66` — `ARAMEX_CLIENT_INFO.UserName` / `.Password`
  / `.AccountPin` (tracking credentials).

Values are **not reproduced here** (KB rule). Rotate them — git history retains committed secrets.

## Provenance

> Drafted by a model from code evidence. **Unverified** — no `verified` block. A human
> (carrier-integrations) must confirm against the cited sources — especially prod hosts, the
> customs request schema, and the ARAMEX-named-but-DTDC sticker key — and add verification
> (`actor: human`) on merge to promote to `stable`.
