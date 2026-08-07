# Shipsy Integration Knowledge Base

A single knowledge base describing how Shipsy connects to external systems — carriers,
sales channels, customer ERP/WMS estates, comms providers, geo providers, customs — expressed
in **Open Knowledge Format (OKF) v0.2**.

> This `README.md` lives at the repo root and is **outside** the OKF bundle. The bundle root is
> [`okf/`](./okf/) — point all tooling there. (A `README.md` at the bundle root would break
> conformance, since every `.md` in a bundle must be a concept, an `index.md`, or a `log.md`.)

## Layout

```
.
├── README.md                       # this file (outside the bundle)
├── CODEOWNERS                      # review routing, mirrors the `owner` field
├── .github/workflows/validate.yml  # conformance gate
├── tools/validate_bundle.py        # the validator (reused by the write broker)
└── okf/                            # ← BUNDLE ROOT
    ├── index.md                    # declares okf_version: "0.2"
    ├── log.md
    ├── platform/                   # cross-cutting: auth, webhooks, retries, rate limits
    ├── carriers/                   # courier/carrier — labels, manifests, tracking
    ├── channels/                   # marketplaces — order ingestion, fulfilment callbacks
    ├── customer-systems/           # customer ERP/WMS integration patterns (no customer names)
    ├── comms/                      # SMS, WhatsApp, email, voice
    ├── geo/                        # geocoding, distance matrix, tiles
    ├── exim/                       # customs, ports, international freight
    └── runbooks/                   # diagnostic playbooks by symptom
```

## Validate locally

```bash
pip install pyyaml
python tools/validate_bundle.py okf            # errors fail the run
python tools/validate_bundle.py okf --strict   # warnings fail too (what CI runs)
```

## Contributing

In v1 the contribution path is chat, via the "Update the Integrations KB" Claude Skill — every
change becomes a bot-authored PR reviewed by the owning team (see `CODEOWNERS`). You can also open
a PR by hand. The non-negotiable content rules:

1. **No secrets** — reference where a credential lives, never its value.
2. **No customer-identifying detail** — name the pattern, not the customer.
3. **Never delete to retire** — set `status: deprecated` and link the replacement.
4. **Renames are breaking changes** — update every inbound link in the same PR.
