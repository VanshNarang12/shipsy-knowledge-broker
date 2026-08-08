---
type: API Endpoint
title: DTDC FDM/BDM → CTBS consignment sync
description: Outbound connector that POSTs prepared FDM/BDM consignment batches to
  the DTDC CTBS /save API and logs each request/response.
owner: carrier-integrations
timestamp: 2026-08-08 00:00:00+00:00
status: draft
stale_after: 2026-11-06
sources:
- alpha-projectx/common/models/riderapp-parts/fdm-bdm-consignment.js (fdmBdmCtbsSync)
- alpha-projectx/common/models/fdm-data-ctbs-sync-logs.json (FDMDataCTBSSyncLogs)
- alpha-projectx/common/models/riderapp-parts/consignments-for-reattempt.js
- alpha-projectx/common/models/riderapp-parts/consignments-for-drs.js
repos:
- alpha-projectx
tags:
- carrier
- dtdc
- ctbs
- fdm
- bdm
- consignment-sync
- outbound
generated:
  actor: machine
  name: model-via-update-skill
  date: '2026-08-08'
---

## Endpoint

`POST <fdm_bdm_ctbs_api_details.url>/save`

**Direction:** Outbound — Shipsy → DTDC CTBS.

Implemented as a single exported async function `fdmBdmCtbsSync(params, options)` in
`common/models/riderapp-parts/fdm-bdm-consignment.js`. It takes a batch of "prepared" consignments
for a **First Delivery Mile (FDM)** or **Branch Delivery Mile (BDM)** flow, POSTs them to CTBS,
persists an audit record, and returns the CTBS response body. Part of the [DTDC integration](./dtdc.md)
(distinct from the `/smarttrackapi/api/franchisee/sync_events` FDM manifest sync documented there).

## Authentication

`Authorization: Basic <fdm_bdm_ctbs_api_details.Authorization>` + `Content-Type: application/json`.
The base64 credential string is read from in-memory org config
(`app.mOrganisationConfig[organisationId].fdm_bdm_ctbs_api_details`). The block must contain `url`
(base URL; the code appends `/save`) and `Authorization`, and must be seeded via migrations in org
config / config-meta before the feature works. A missing block throws immediately.

## Request payload

```js
{
  consignmentDetails, // array of consignment detail objects (see below)
  type,               // 'FDM' | 'BDM'
  nodeId,             // workflow node/stage, e.g. O_LM_FDM, O_LM_BDM, O_Excess_FDM, O_Excess_PrepareDRS
  preparationDateTime // current time, ISO string, stamped at call time
}
```

Each consignment detail object:

```json
{
  "consignmentNumber": " ",
  "franchiseeCode": " ",
  "officeCode": " ",
  "actualWeight": 0.0,
  "destPincode": " ",
  "employeeCode": " "
}
```

- `type === 'BDM'` → every consignment **must** carry an `employeeCode`.
- `type === 'FDM'` → every consignment **must** carry a `franchiseeCode`.

POSTed with a fixed **30s timeout** and full-response resolution.

### Function inputs

`params`: `consignments` (non-empty array; required), `type` (`FDM`|`BDM`; required),
`organisationId` (required; org CTBS config lookup), `nodeId` (required),
`employeeCode`/`scanType` (only stored for Excess nodes, see below).
`options.existingDataId` (optional): if present the log record is **updated** in place instead of
a new one being created.

## Response

Returns the parsed CTBS response body (`response.body`) — typically an array of per-consignment
result objects, each with a `message` field.

## Validation & errors

- Throws if `fdm_bdm_ctbs_api_details` is missing from org config.
- `consignments` must be present and non-empty; `type` must be `FDM` or `BDM` (anything else throws);
  per-consignment code checks (employeeCode for BDM, franchiseeCode for FDM); `nodeId` required.
- **Errors are logged *and* re-thrown** — on the HTTP/error path the log status is `FAILURE`,
  `responseBody = err.error`, the log is saved, and the error propagates. Callers must try/catch.

## Success/failure determination

Persisted via `addOrUpdateLogs(logsToSave, existingDataId)` →
`app.models.fdmBdmCtbsSync.update({ id: existingDataId }, logsToSave)` when `existingDataId` is set,
else `app.models.fdmBdmCtbsSync.create(logsToSave)`.

On a successful HTTP call, status defaults to `'FAILURE'` and is flipped to `'SUCCESS'` only if
**any** item in `response.body` has `message` equal to `'bdm prepared successfully'` or
`'fdm prepared successfully'`.

> ⚠ `SUCCESS` means *at least one* consignment in the batch was prepared, **not all**. Individual
> per-item failures remain in `response.body` and must be inspected by the caller.

## Log record (collection `fdmBdmCtbsSync`)

Mongo-backed, non-public model (`server/model-config.json`); schema
`FDMDataCTBSSyncLogs` in `common/models/fdm-data-ctbs-sync-logs.json` — timestamped, schema-less
(`properties: {}`), so fields are stored dynamically. Indexes live in `db_migrations/`
(`*_create_index_for_fdmBdmCtbsSync.txt`, `*-indexes-on-fdmbdmctbssync.txt`).

```js
{
  referenceNumberList, // [<consignmentNumber>, ...]
  requestBody,         // full body sent to CTBS
  eventTime,           // Date
  nodeId,              // string
  status,              // 'SUCCESS' | 'FAILURE'
  responseBody,        // CTBS body | err.error
  // Excess nodes only:
  franchiseeCode,      // consignments[0].franchiseeCode
  employeeCode,        // params.employeeCode (default '')
  scanType,            // params.scanType (default '')
}
```

### Excess-node handling

When `nodeId === 'O_Excess_FDM'` or `'O_Excess_PrepareDRS'`, three extra fields
(`franchiseeCode`, `employeeCode`, `scanType`) are attached to the log record, making
excess-consignment logs queryable by franchisee/employee/scan for the DRS excess flow.

## Callers & consumers

- **`consignments-for-reattempt.js`** — reattempt flow. Derives `type`/`nodeId` from hub type
  (`branch` → `BDM`/`O_LM_BDM`, else `FDM`/`O_LM_FDM`), calls create-only (no `existingDataId`),
  and filters the response for non-success messages to report errors.
- **`consignments-for-drs.js`** — DRS excess flow. Uses `O_Excess_FDM` / `O_Excess_PrepareDRS`,
  looks up an existing log via `findOne(...)` and passes its id as `existingDataId` (update, not
  duplicate). Also writes a `Rider Rejected` failure log directly (bypassing the API) when
  weight/pincode are missing.
- Read-side: `dashboard-parts/erp-sync-logs-module.js`, `dashboard-parts/excess-consignments-api.js`.

## Gotchas

- **In-memory org config dependency** — relies on `app.mOrganisationConfig[organisationId]`; a
  cold/missing entry throws on `fdm_bdm_ctbs_api_details`.
- **Optimistic status** — `SUCCESS` = at least one item prepared, not all.
- **Errors logged and re-thrown** — wrap in try/catch to stop propagation.
- **`update` is keyed by `{ id: existingDataId }`** — assumes the caller resolved a single record.
- **Fixed 30s timeout** — slow CTBS responses surface as request-promise errors → `FAILURE` logs.

## Related

Part of the [DTDC integration](./dtdc.md).

## Provenance

> Drafted from a supplied engineering reference doc for `fdm-bdm-consignment.js`. **Unverified** —
> no `verified` block. Confirm against the cited sources (especially the CTBS `/save` contract, the
> node ids, and the success-message strings) and add human verification (`actor: human`) on merge.
