---
type: Integration
title: Transactional email (multi-provider)
description: Pluggable transactional email via SendGrid, Mailgun, Sinch/ACL Emails and AWS SES.
owner: platform-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - seller-profile-service/src/mailing/services/ (sinch.mailing.service.ts, maingun.mailing.service.ts)
  - online-booking-backend/app/lib/emailClient.js, app/lib/mail.js
  - alpha-projectx/lib/mail-helper.js
  - alpha-scripts/dtdc-email-service/helper.js
repos: [seller-profile-service, online-booking-backend, alpha-projectx, alpha-project-raven, alpha-scripts, lambda-scripts]
tags: [comms, email, multi-provider]
---

## What this is

Transactional email with runtime provider selection across SendGrid, Mailgun, Sinch (ACL Emails) and AWS SES. Documented as one concept because the providers are pluggable behind one mailing layer.

## Where it lives in code

- `seller-profile-service/src/mailing/services/ (sinch.mailing.service.ts, maingun.mailing.service.ts)`
- `online-booking-backend/app/lib/emailClient.js, app/lib/mail.js`
- `alpha-projectx/lib/mail-helper.js`
- `alpha-scripts/dtdc-email-service/helper.js`

## Endpoints / hosts observed

- `api.mailgun.net/v3/<domain>/messages (Mailgun; domain e.g. mailrly.dtdc.com)`
- `api-uat.aclemails.com/v1/mail/send (Sinch/ACL, Bearer auth)`
- `SendGrid API (SendGridAPIClient / @sendgrid/mail)`
- `AWS SES (@aws-sdk/client-ses)`

## Authentication (observed)

Per-provider API keys; provider chosen at runtime.

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
