#!/usr/bin/env python3
"""OKF v0.2 bundle validator for the Shipsy Integration Knowledge Base.

Implements the rule table in the tech design (Appendix A). Two severity levels:

  ERROR   - the bundle is not conformant OKF. Always fails.
  WARNING - a house-rule breach. Fails only under --strict (which CI uses).

Usage:
    python tools/validate_bundle.py okf            # errors fail, warnings print
    python tools/validate_bundle.py okf --strict   # warnings fail too (CI mode)

This same module is intended to be reused by the write broker before it opens a PR,
so keep it dependency-light (pyyaml only) and importable.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

# ── Configuration: the house rules ────────────────────────────────────────────

TYPE_VOCABULARY = {
    "Integration",
    "API Endpoint",
    "Webhook",
    "Field Mapping",
    "Auth Scheme",
    "Platform Convention",
    "Runbook",
    "Deprecation",
}

STATUS_VALUES = {"draft", "stable", "deprecated"}

REQUIRED_HOUSE_FIELDS = ("title", "description", "owner", "timestamp")

# Cheap, high-signal secret heuristics. The broker runs a stricter scan; this is
# the backstop that keeps obvious leaks out of git.
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),                       # AWS access key id
    re.compile(r"ghp_[A-Za-z0-9]{36}"),                    # GitHub PAT
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),           # Slack token
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),  # JWT
    re.compile(r"(?i)(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
]

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*(?:\n(.*))?$", re.DOTALL)


# ── Finding plumbing ──────────────────────────────────────────────────────────

@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, path: Path, msg: str) -> None:
        self.errors.append(f"ERROR   {path}: {msg}")

    def warn(self, path: Path, msg: str) -> None:
        self.warnings.append(f"WARNING {path}: {msg}")


def split_frontmatter(text: str) -> tuple[dict | None, str, str | None]:
    """Return (frontmatter_dict, body, error). frontmatter_dict is None if absent
    or unparseable; error is a message when YAML failed to parse."""
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None, text, None
    raw, body = m.group(1), (m.group(2) or "")
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        return None, body, f"unparseable YAML frontmatter: {exc}"
    if not isinstance(data, dict):
        return None, body, "frontmatter is not a YAML mapping"
    return data, body, None


def is_iso_date(value) -> bool:
    if not isinstance(value, (str, dt.date)):
        return False
    if isinstance(value, dt.date):
        return True
    return bool(ISO_DATE.match(value))


def is_iso_datetime(value) -> bool:
    if isinstance(value, (dt.date, dt.datetime)):
        return True
    if not isinstance(value, str):
        return False
    try:
        dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def parse_date(value) -> dt.date | None:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and ISO_DATE.match(value):
        return dt.date.fromisoformat(value)
    return None


def scan_secrets(text: str) -> list[str]:
    hits = []
    for pat in SECRET_PATTERNS:
        if pat.search(text):
            hits.append(pat.pattern)
    return hits


# ── Per-file checks ────────────────────────────────────────────────────────────

def check_root_index(path: Path, text: str, rep: Report) -> None:
    data, _, err = split_frontmatter(text)
    if err or data is None:
        rep.error(path, "root index.md must have YAML frontmatter declaring okf_version")
        return
    extra = set(data.keys()) - {"okf_version"}
    if extra:
        rep.error(path, f"root index.md may only declare okf_version; found extra keys: {sorted(extra)}")
    if "okf_version" not in data:
        rep.error(path, "root index.md must declare okf_version")


def check_nested_index(path: Path, text: str, rep: Report) -> None:
    data, _, _ = split_frontmatter(text)
    if data is not None:
        rep.error(path, "non-root index.md must have NO frontmatter")


def check_log(path: Path, text: str, rep: Report) -> None:
    data, _, _ = split_frontmatter(text)
    if data is not None:
        rep.error(path, "log.md must not have frontmatter")
    for line in text.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if not ISO_DATE.match(heading):
                rep.error(path, f"log.md '##' heading must be ISO 8601 YYYY-MM-DD, got: {heading!r}")


def check_concept(path: Path, text: str, bundle_root: Path, all_paths: set[Path], rep: Report,
                  today: dt.date) -> None:
    data, body, err = split_frontmatter(text)

    # ERROR: unparseable / missing frontmatter
    if err:
        rep.error(path, err)
        return
    if data is None:
        rep.error(path, "concept has no parseable YAML frontmatter")
        return

    # ERROR: type
    ctype = data.get("type")
    if not ctype or not str(ctype).strip():
        rep.error(path, "concept has empty or missing 'type'")
    elif ctype not in TYPE_VOCABULARY:
        rep.warn(path, f"'type: {ctype}' is not in the vocabulary {sorted(TYPE_VOCABULARY)}")

    # WARNING: required house fields
    for f in REQUIRED_HOUSE_FIELDS:
        if not data.get(f):
            rep.warn(path, f"missing required house field '{f}'")

    # WARNING: status
    status = data.get("status")
    if status is not None and status not in STATUS_VALUES:
        rep.warn(path, f"'status: {status}' not in {sorted(STATUS_VALUES)}")

    # WARNING: timestamp ISO 8601
    ts = data.get("timestamp")
    if ts is not None and not is_iso_datetime(ts):
        rep.warn(path, f"'timestamp' is not ISO 8601: {ts!r}")

    # WARNING: stale_after ISO + past
    stale = data.get("stale_after")
    if stale is not None:
        if not is_iso_date(stale):
            rep.warn(path, f"'stale_after' is not an ISO 8601 date: {stale!r}")
        else:
            d = parse_date(stale)
            if d and d < today:
                rep.warn(path, f"'stale_after' {d} is in the past — due for re-verification")

    # WARNING: deprecated needs a migration path
    if status == "deprecated":
        if not re.search(r"(?i)(migrat|replac|superseded|use instead|successor)", body):
            rep.warn(path, "status: deprecated but body describes no migration/replacement path")

    # ERROR: secrets (backstop)
    for hit in scan_secrets(text):
        rep.error(path, f"suspected secret detected (pattern: {hit}) — rotate it, do not just delete")

    # WARNING: broken cross-links (relative .md links only)
    for target in extract_md_links(body):
        resolved = (path.parent / target).resolve()
        if resolved not in all_paths:
            rep.warn(path, f"broken cross-link -> {target}")


MD_LINK_RE = re.compile(r"\]\(([^)]+\.md)(?:#[^)]*)?\)")


def extract_md_links(body: str) -> list[str]:
    out = []
    for m in MD_LINK_RE.finditer(body):
        target = m.group(1)
        if target.startswith(("http://", "https://", "/")):
            continue
        out.append(target)
    return out


# ── Bundle walk ─────────────────────────────────────────────────────────────────

def validate_bundle(bundle_root: Path, strict: bool, today: dt.date) -> Report:
    rep = Report()
    if not bundle_root.is_dir():
        rep.error(bundle_root, "bundle root does not exist or is not a directory")
        return rep

    md_files = sorted(bundle_root.rglob("*.md"))
    all_paths = {p.resolve() for p in md_files}

    root_index = (bundle_root / "index.md").resolve()
    saw_root_index = False

    for path in md_files:
        text = path.read_text(encoding="utf-8")
        name = path.name

        if path.resolve() == root_index:
            saw_root_index = True
            check_root_index(path, text, rep)
        elif name == "index.md":
            check_nested_index(path, text, rep)
        elif name == "log.md":
            check_log(path, text, rep)
        else:
            check_concept(path, text, bundle_root, all_paths, rep, today)

    if not saw_root_index:
        rep.error(bundle_root, "bundle root is missing index.md")

    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate an OKF v0.2 bundle.")
    ap.add_argument("bundle", type=Path, help="path to the bundle root (e.g. okf)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures (CI mode)")
    args = ap.parse_args()

    today = dt.date.today()
    rep = validate_bundle(args.bundle, args.strict, today)

    for line in rep.errors:
        print(line)
    for line in rep.warnings:
        print(line)

    n_err, n_warn = len(rep.errors), len(rep.warnings)
    print(f"\n{n_err} error(s), {n_warn} warning(s).")

    if n_err:
        return 1
    if args.strict and n_warn:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
