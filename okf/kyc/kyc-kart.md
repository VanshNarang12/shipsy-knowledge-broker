---
type: Integration
title: KYC Kart
description: KYC Kart identity verification — Aadhaar, PAN and GST validation.
owner: platform-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - seller-profile-service/src/kycverification/kycverification.service.ts (validateAadhaarFromKycKart, validatePanFromKycKart, validateGstFromKycKart)
repos: [seller-profile-service]
tags: [kyc, identity, kyckart]
---

## What this is

KYC / identity verification via KYC Kart: Aadhaar, PAN and GST validation. Default KYC strategy in the seller-profile service.

## Where it lives in code

- `seller-profile-service/src/kycverification/kycverification.service.ts (validateAadhaarFromKycKart, validatePanFromKycKart, validateGstFromKycKart)`

## Endpoints / hosts observed

- `https://api.kyckart.com`

## Authentication (observed)

API key (KYC_KART_SERVICE_INTEGRATION_CONFIG).

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
