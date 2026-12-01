"""Provider-neutral registry for GhostCorp social accounts and content rights.

This module records account ownership, AI operator assignments, monetization
eligibility observations, and content-rights decisions. It does not create
third-party accounts, store credentials, download platform content, or publish.
Those actions require separate provider adapters and policy approvals.
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
import uuid
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse


ACCOUNT_STATES = {"planned", "prepared", "pending_owner_action", "active", "restricted", "closed"}
ACCOUNT_TYPES = {"organization", "brand", "creator"}
MONETIZATION_STATES = {
    "unknown", "not_available", "not_eligible", "eligible", "applied",
    "pending", "approved", "rejected", "suspended",
}
RIGHTS_BASES = {"owned", "licensed", "creator_permission", "public_domain", "platform_native"}
RIGHTS_STATES = {"pending", "cleared", "rejected", "expired"}
_SECRETISH = re.compile(r"(?:token|secret|password|api[_-]?key|bearer)\s*[:=]", re.I)


class SocialRegistryError(ValueError):
    """Raised when a social account, program, or rights record is invalid."""


@dataclass(frozen=True)
class SocialAccount:
    account_id: str
    platform: str
    handle: str
    owner_entity: str
    operator_agent_id: str
    account_type: str = "organization"
    status: str = "planned"
    credentials_ref: str | None = None


@dataclass(frozen=True)
class MonetizationProgram:
    program_id: str
    account_id: str
    name: str
    revenue_type: str
    status: str = "unknown"
    source_url: str | None = None
    checked_at: float | None = None
    notes: str = ""


@dataclass(frozen=True)
class ContentRights:
    asset_id: str
    source_url: str
    rights_basis: str
    status: str
    permitted_platforms: tuple[str, ...]
    rights_holder: str
    evidence_ref: str | None = None
    expires_at: float | None = None
    original_contribution: str = ""


def _required(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SocialRegistryError(f"{label} is required")
    return value.strip()


def _http_url(value: str, label: str) -> str:
    value = _required(value, label)
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        raise SocialRegistryError(f"{label} must be an absolute HTTP(S) URL without embedded credentials")
    return value


def _credentials_reference(value: str | None) -> str | None:
    if value is None:
        return None
    value = _required(value, "credentials_ref")
    if _SECRETISH.search(value) or not value.startswith(("vault://", "secrets://")):
        raise SocialRegistryError("Store only a vault:// or secrets:// reference, never a credential value")
    return value


class SocialMediaRegistry:
    """SQLite registry; third-party account creation remains a separate action."""

    def __init__(self, database: str = ":memory:"):
        self._db = sqlite3.connect(database, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._initialize()

    def _initialize(self) -> None:
        with self._db:
            self._db.executescript("""
                PRAGMA foreign_keys = ON;
                CREATE TABLE IF NOT EXISTS social_accounts (
                    account_id TEXT PRIMARY KEY,
                    platform TEXT NOT NULL,
                    handle TEXT NOT NULL,
                    owner_entity TEXT NOT NULL,
                    operator_agent_id TEXT NOT NULL,
                    account_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    credentials_ref TEXT,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    UNIQUE(platform, handle)
                );
                CREATE TABLE IF NOT EXISTS monetization_programs (
                    program_id TEXT NOT NULL,
                    account_id TEXT NOT NULL REFERENCES social_accounts(account_id),
                    name TEXT NOT NULL,
                    revenue_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    source_url TEXT,
                    checked_at REAL,
                    notes TEXT NOT NULL DEFAULT '',
                    updated_at REAL NOT NULL,
                    PRIMARY KEY(program_id, account_id)
                );
                CREATE TABLE IF NOT EXISTS content_rights (
                    asset_id TEXT PRIMARY KEY,
                    source_url TEXT NOT NULL,
                    rights_basis TEXT NOT NULL,
                    status TEXT NOT NULL,
                    permitted_platforms_json TEXT NOT NULL,
                    rights_holder TEXT NOT NULL,
                    evidence_ref TEXT,
                    expires_at REAL,
                    original_contribution TEXT NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS social_registry_events (
                    event_id TEXT PRIMARY KEY,
                    actor_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
            """)

    def close(self) -> None:
        self._db.close()

    def _event(self, actor_id: str, event_type: str, payload: dict[str, Any]) -> None:
        self._db.execute(
            "INSERT INTO social_registry_events VALUES(?,?,?,?,?)",
            (str(uuid.uuid4()), actor_id, event_type, json.dumps(payload, sort_keys=True), time.time()),
        )

    def create_account(self, account: SocialAccount, actor_id: str) -> dict[str, Any]:
        actor_id = _required(actor_id, "actor_id")
        account_id = _required(account.account_id, "account_id")
        platform = _required(account.platform, "platform").lower()
        handle = _required(account.handle, "handle")
        owner = _required(account.owner_entity, "owner_entity")
        operator = _required(account.operator_agent_id, "operator_agent_id")
        if account.account_type not in ACCOUNT_TYPES:
            raise SocialRegistryError("Unsupported account_type")
        if account.status not in ACCOUNT_STATES:
            raise SocialRegistryError("Unsupported account status")
        credential_ref = _credentials_reference(account.credentials_ref)
        now = time.time()
        with self._db:
            self._db.execute(
                """INSERT INTO social_accounts
                   (account_id, platform, handle, owner_entity, operator_agent_id,
                    account_type, status, credentials_ref, created_at, updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (account_id, platform, handle, owner, operator, account.account_type,
                 account.status, credential_ref, now, now),
            )
            self._event(actor_id, "social_account_registered", {
                "account_id": account_id, "platform": platform, "handle": handle,
                "owner_entity": owner, "operator_agent_id": operator,
                "account_type": account.account_type, "status": account.status,
            })
        return self.account(account_id)  # type: ignore[return-value]

    def account(self, account_id: str) -> dict[str, Any] | None:
        row = self._db.execute(
            "SELECT * FROM social_accounts WHERE account_id=?", (account_id,)
        ).fetchone()
        return dict(row) if row else None

    def accounts(self) -> list[dict[str, Any]]:
        rows = self._db.execute(
            "SELECT * FROM social_accounts ORDER BY platform, handle"
        ).fetchall()
        return [dict(row) for row in rows]

    def set_account_status(self, account_id: str, status: str, actor_id: str) -> None:
        if status not in ACCOUNT_STATES:
            raise SocialRegistryError("Unsupported account status")
        actor_id = _required(actor_id, "actor_id")
        with self._db:
            cur = self._db.execute(
                "UPDATE social_accounts SET status=?, updated_at=? WHERE account_id=?",
                (status, time.time(), account_id),
            )
            if cur.rowcount != 1:
                raise KeyError(account_id)
            self._event(actor_id, "social_account_status_changed", {
                "account_id": account_id, "status": status,
            })

    def record_program(self, program: MonetizationProgram, actor_id: str) -> dict[str, Any]:
        actor_id = _required(actor_id, "actor_id")
        program_id = _required(program.program_id, "program_id")
        account_id = _required(program.account_id, "account_id")
        name = _required(program.name, "name")
        revenue_type = _required(program.revenue_type, "revenue_type")
        if program.status not in MONETIZATION_STATES:
            raise SocialRegistryError("Unsupported monetization status")
        source_url = _http_url(program.source_url, "source_url") if program.source_url else None
        if program.status != "unknown" and (source_url is None or program.checked_at is None):
            raise SocialRegistryError("A sourced eligibility status requires source_url and checked_at")
        with self._db:
            if self.account(account_id) is None:
                raise KeyError(account_id)
            self._db.execute(
                """INSERT INTO monetization_programs
                   (program_id, account_id, name, revenue_type, status, source_url,
                    checked_at, notes, updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(program_id, account_id) DO UPDATE SET
                    name=excluded.name, revenue_type=excluded.revenue_type,
                    status=excluded.status, source_url=excluded.source_url,
                    checked_at=excluded.checked_at, notes=excluded.notes,
                    updated_at=excluded.updated_at""",
                (program_id, account_id, name, revenue_type, program.status,
                 source_url, program.checked_at, program.notes, time.time()),
            )
            self._event(actor_id, "monetization_program_recorded", {
                "program_id": program_id, "account_id": account_id,
                "status": program.status, "source_url": source_url,
                "checked_at": program.checked_at,
            })
        return self.program(account_id, program_id)  # type: ignore[return-value]

    def program(self, account_id: str, program_id: str) -> dict[str, Any] | None:
        row = self._db.execute(
            "SELECT * FROM monetization_programs WHERE account_id=? AND program_id=?",
            (account_id, program_id),
        ).fetchone()
        return dict(row) if row else None

    def programs(self, account_id: str | None = None) -> list[dict[str, Any]]:
        if account_id:
            rows = self._db.execute(
                "SELECT * FROM monetization_programs WHERE account_id=? ORDER BY name",
                (account_id,),
            ).fetchall()
        else:
            rows = self._db.execute(
                "SELECT * FROM monetization_programs ORDER BY account_id, name"
            ).fetchall()
        return [dict(row) for row in rows]

    def record_content_rights(self, rights: ContentRights, actor_id: str) -> dict[str, Any]:
        actor_id = _required(actor_id, "actor_id")
        asset_id = _required(rights.asset_id, "asset_id")
        source_url = _http_url(rights.source_url, "source_url")
        holder = _required(rights.rights_holder, "rights_holder")
        if rights.rights_basis not in RIGHTS_BASES or rights.status not in RIGHTS_STATES:
            raise SocialRegistryError("Unsupported rights basis or status")
        platforms = sorted({_required(p, "permitted platform").lower() for p in rights.permitted_platforms})
        if not platforms:
            raise SocialRegistryError("At least one permitted platform is required")
        evidence = _required(rights.evidence_ref, "evidence_ref") if rights.evidence_ref else None
        if rights.status == "cleared" and not evidence:
            raise SocialRegistryError("Cleared rights require an evidence reference")
        with self._db:
            self._db.execute(
                """INSERT INTO content_rights
                   (asset_id, source_url, rights_basis, status, permitted_platforms_json,
                    rights_holder, evidence_ref, expires_at, original_contribution, updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(asset_id) DO UPDATE SET
                    source_url=excluded.source_url, rights_basis=excluded.rights_basis,
                    status=excluded.status, permitted_platforms_json=excluded.permitted_platforms_json,
                    rights_holder=excluded.rights_holder, evidence_ref=excluded.evidence_ref,
                    expires_at=excluded.expires_at, original_contribution=excluded.original_contribution,
                    updated_at=excluded.updated_at""",
                (asset_id, source_url, rights.rights_basis, rights.status,
                 json.dumps(platforms), holder, evidence, rights.expires_at,
                 rights.original_contribution, time.time()),
            )
            self._event(actor_id, "content_rights_recorded", {
                "asset_id": asset_id, "rights_basis": rights.rights_basis,
                "status": rights.status, "permitted_platforms": platforms,
                "evidence_ref": evidence,
            })
        return self.content_rights(asset_id)  # type: ignore[return-value]

    def content_rights(self, asset_id: str) -> dict[str, Any] | None:
        row = self._db.execute(
            "SELECT * FROM content_rights WHERE asset_id=?", (asset_id,)
        ).fetchone()
        if not row:
            return None
        result = dict(row)
        result["permitted_platforms"] = json.loads(result.pop("permitted_platforms_json"))
        return result

    def can_publish(self, asset_id: str, platform: str, now: float | None = None) -> bool:
        record = self.content_rights(asset_id)
        if record is None or record["status"] != "cleared":
            return False
        if record["expires_at"] is not None and record["expires_at"] <= (now or time.time()):
            return False
        return platform.lower() in record["permitted_platforms"] or "*" in record["permitted_platforms"]

    def events(self, limit: int = 100) -> list[dict[str, Any]]:
        if limit < 1:
            raise ValueError("limit must be positive")
        rows = self._db.execute(
            "SELECT * FROM social_registry_events ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {**dict(row), "payload": json.loads(row["payload_json"])}
            for row in rows
        ]


__all__ = [
    "ContentRights", "MonetizationProgram", "SocialAccount",
    "SocialMediaRegistry", "SocialRegistryError",
]
