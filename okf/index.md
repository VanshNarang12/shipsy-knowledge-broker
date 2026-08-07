---
okf_version: "0.2"
---

# Shipsy Integration Knowledge Base

How Shipsy connects to external systems. Navigate by domain; every concept is one markdown file
with a `type` from the vocabulary below.

## Directories

- [`platform/`](./platform/) — cross-cutting rules: auth, webhooks, retries, rate limits.
- [`carriers/`](./carriers/) — courier/carrier integrations: labels, manifests, tracking.
- [`channels/`](./channels/) — marketplaces, storefronts & POS/OMS: order ingestion, fulfilment callbacks.
- [`payments/`](./payments/) — payment gateways Shipsy collects through or reconciles against.
- [`customer-systems/`](./customer-systems/) — customer ERP/WMS integration *patterns* (no customer names).
- [`comms/`](./comms/) — SMS, WhatsApp, voice, email, push, alerting.
- [`geo/`](./geo/) — geocoding, places, directions, addressing.
- [`exim/`](./exim/) — customs, ports, international freight / EDI.
- [`kyc/`](./kyc/) — KYC / identity verification and OTP partners.
- [`runbooks/`](./runbooks/) — diagnostic playbooks by symptom.

## Type vocabulary

| `type` | Meaning |
|---|---|
| `Integration` | One external counterparty, end to end. Entry point for that system. |
| `API Endpoint` | A single endpoint Shipsy calls or exposes. |
| `Webhook` | An inbound callback Shipsy receives. |
| `Field Mapping` | Translation between a Shipsy entity and an external schema. |
| `Auth Scheme` | How credentials are obtained, stored, rotated, presented. |
| `Platform Convention` | A rule holding across integrations. |
| `Runbook` | Ordered diagnostic steps for a named failure mode. |
| `Deprecation` | A contract being retired, with dates and migration path. |
