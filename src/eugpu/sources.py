"""The watched pages: which part of which page backs which routes."""

from __future__ import annotations

import re
from pathlib import Path

import soupsieve
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from eugpu._yaml import check_https, check_kebab, read_yaml


class SourcesError(ValueError):
    """The sources file is missing or invalid."""


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    url: str
    selector: str
    routes: list[str] = Field(min_length=1)
    ignore: list[str] = []

    _id = field_validator("id")(classmethod(lambda cls, v: check_kebab(v)))
    _url = field_validator("url")(classmethod(lambda cls, v: check_https(v)))

    @field_validator("selector")
    @classmethod
    def _selector(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("selector must not be empty")
        try:
            soupsieve.compile(v)
        except soupsieve.SelectorSyntaxError as exc:
            raise ValueError(f"selector {v!r} is not a valid CSS selector: {exc}") from exc
        return v

    @field_validator("ignore")
    @classmethod
    def _ignore(cls, v: list[str]) -> list[str]:
        for pattern in v:
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(f"ignore pattern {pattern!r} is not a valid regex: {exc}") from exc
        return v


class SourcesFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sources: list[Source] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_ids(self) -> SourcesFile:
        seen: set[str] = set()
        for source in self.sources:
            if source.id in seen:
                raise ValueError(f"duplicate source id {source.id!r}")
            seen.add(source.id)
        return self

    def covered_route_ids(self) -> set[str]:
        return {rid for s in self.sources for rid in s.routes}


def load_sources(path: Path, route_ids: set[str]) -> SourcesFile:
    data = read_yaml(path, SourcesError)
    try:
        sf = SourcesFile.model_validate(data)
    except ValidationError as exc:
        raise SourcesError(f"{path}: {exc}") from exc
    unknown = sf.covered_route_ids() - set(route_ids)
    if unknown:
        raise SourcesError(f"{path}: unknown route ids {sorted(unknown)}")
    return sf
