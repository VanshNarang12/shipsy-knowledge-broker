---
type: Integration
title: Slack
description: Slack incoming webhooks and file uploads for operational alerting.
owner: platform-integrations
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - alpha-project-raven/lib/slack-sender.js
  - alpha-download-handler/src/utilities.ts (uploadFileToSlack, sendToSlack)
  - alpha-projectx/lib/helpfulls.js
repos: [alpha-project-raven, alpha-download-handler, online-booking-backend, alpha-projectx, seller-profile-service, alpha-scripts, lambda-scripts]
tags: [comms, alerting, slack]
---

## What this is

Operational alerting via Slack incoming webhooks (hooks.slack.com) and file uploads (files.upload). Used in nearly every repo.

## Where it lives in code

- `alpha-project-raven/lib/slack-sender.js`
- `alpha-download-handler/src/utilities.ts (uploadFileToSlack, sendToSlack)`
- `alpha-projectx/lib/helpfulls.js`

## Endpoints / hosts observed

- `https://hooks.slack.com/... (incoming webhooks)`
- `https://slack.com/api/files.upload`

## Authentication (observed)

Webhook URLs and/or bot token per usage.

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
