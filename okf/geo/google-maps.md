---
type: Integration
title: Google Maps Platform
description: Google Maps geocoding, places, directions and static maps.
owner: routing
timestamp: 2026-08-07T00:00:00Z
status: draft
stale_after: 2026-11-05
generated:
  actor: machine
  name: claude-opus-4-8
  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.
sources:
  - online-booking-backend/app/lib/google-maps.js, app/api/google-maps-api/
  - alpha-projectx/lib/geocode/geocoding.js
  - alpha-consignment-label/app/api/printEpod.js (static maps)
  - lambda-scripts/jfl-scoring-lambda/jfl/jfl_rider_score.py (directions)
repos: [online-booking-backend, alpha-projectx, alpha-consignment-label, lambda-scripts]
tags: [geo, google-maps, geocoding]
---

## What this is

Google Maps Platform used for geocoding, place text-search/autocomplete, directions (rider scoring) and static map images. Uses per-org and internal API keys.

## Where it lives in code

- `online-booking-backend/app/lib/google-maps.js, app/api/google-maps-api/`
- `alpha-projectx/lib/geocode/geocoding.js`
- `alpha-consignment-label/app/api/printEpod.js (static maps)`
- `lambda-scripts/jfl-scoring-lambda/jfl/jfl_rider_score.py (directions)`

## Endpoints / hosts observed

- `https://maps.googleapis.com/maps/api/geocode/json`
- `https://maps.googleapis.com/maps/api/place/textsearch/json`
- `https://maps.googleapis.com/maps/api/staticmap`

## Authentication (observed)

API key (`key=` query param); GOOGLE_API_KEY / per-org keys.

## Not yet documented

Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact credential locations are **not** captured here. Confirm against the cited source files before relying on this concept.

## Provenance

> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. A human must confirm the claims above against the cited sources and add verification (`actor: human`) on merge to promote this to `stable`.
