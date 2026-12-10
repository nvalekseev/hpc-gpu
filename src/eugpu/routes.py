"""The routes data: every way to get public GPU compute in Europe."""

from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from eugpu._yaml import check_https, check_kebab, read_yaml

Status = Literal["open", "closed", "continuous", "upcoming"]
Audience = Literal["startup", "sme", "industry", "academia", "public"]
Cost = Literal["free", "free-for-open-research", "paid", "not-stated"]

STATUS_WORDS: dict[str, str] = {
    "open": "Open",
    "closed": "Closed",
    "continuous": "Continuous",
    "upcoming": "Upcoming",
}

STALE_AFTER = timedelta(days=30)
_SCOPE = re.compile(r"^(EU|[A-Z]{2})$")


class RoutesError(ValueError):
    """The routes file is missing or invalid."""


class Route(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    provider: str
    scope: str
    audience: list[Audience] = []
    eligibility: str | None = None
    gpu_hours: str
    duration: str
    time_to_access: str | None = None
    cost: Cost
    status: Status
    status_note: str | None = None
    cutoffs: list[date] = []
    cutoff_time: str | None = None
    call_closes: date | None = None
    machines: list[str] = []
    url: str
    verified: date

    _id = field_validator("id")(classmethod(lambda cls, v: check_kebab(v)))
    _url = field_validator("url")(classmethod(lambda cls, v: check_https(v)))

    @field_validator("scope")
    @classmethod
    def _scope(cls, v: str) -> str:
        if not _SCOPE.match(v):
            raise ValueError(f"scope {v!r} must be EU or a two-letter country code such as IT")
        return v

    @field_validator("cutoffs")
    @classmethod
    def _sorted(cls, v: list[date]) -> list[date]:
        if v != sorted(v):
            raise ValueError("cutoffs must be sorted, earliest first")
        twice = sorted({d for d in v if v.count(d) > 1})
        if twice:
            raise ValueError(f"cut-off {twice[0]} is listed twice (calendar UIDs must be unique)")
        return v

    @model_validator(mode="after")
    def _audience_stated(self) -> Route:
        # only a route that is not open yet may leave it out: its page often does not say yet
        if not self.audience and self.status != "upcoming":
            raise ValueError("audience must list at least one group unless the route is upcoming")
        return self

    @model_validator(mode="after")
    def _closes_after_cutoffs(self) -> Route:
        if self.call_closes and self.cutoffs and self.call_closes < self.cutoffs[-1]:
            raise ValueError(f"call_closes {self.call_closes} is before the last cut-off {self.cutoffs[-1]}")
        return self


class RoutesFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    last_reviewed: date
    routes: list[Route] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_ids(self) -> RoutesFile:
        seen: set[str] = set()
        for route in self.routes:
            if route.id in seen:
                raise ValueError(f"duplicate route id {route.id!r}")
            seen.add(route.id)
        return self

    def ids(self) -> set[str]:
        return {r.id for r in self.routes}


def load_routes(path: Path) -> RoutesFile:
    data = read_yaml(path, RoutesError)
    try:
        return RoutesFile.model_validate(data)
    except ValidationError as exc:
        raise RoutesError(f"{path}: {exc}") from exc


def route_warnings(rf: RoutesFile, today: date) -> list[str]:
    """Problems worth a look that should not fail the build."""
    warnings = []
    for route in rf.routes:
        if route.status == "closed" and any(c >= today for c in route.cutoffs):
            warnings.append(f"{route.id}: status is closed but it lists future cut-offs")
        if route.status in ("open", "continuous") and route.cutoffs and next_cutoff(route, today) is None:
            warnings.append(f"{route.id}: open but no future cut-off listed; check the official page for new dates")
        if route.verified > today:
            warnings.append(f"{route.id}: verified date {route.verified} is in the future (typo?)")
        elif today - route.verified > STALE_AFTER:
            warnings.append(f"{route.id}: last verified {route.verified}, more than 30 days ago")
    return warnings


def stale_routes(rf: RoutesFile, today: date) -> list[Route]:
    return [r for r in rf.routes if today - r.verified > STALE_AFTER]


def next_cutoff(route: Route, today: date) -> date | None:
    for cutoff in route.cutoffs:
        if cutoff >= today:
            return cutoff
    if route.call_closes and route.call_closes >= today:
        return route.call_closes
    return None


def display_status(route: Route, today: date) -> str:
    if route.call_closes and route.call_closes < today:
        return f"Closed (call ended {route.call_closes.isoformat()})"
    word = STATUS_WORDS[route.status]
    return f"{word} ({route.status_note})" if route.status_note else word
