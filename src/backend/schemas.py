from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Capacity = Annotated[int, Field(strict=True, ge=0, le=2147483647)]


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Request):
    username: NonEmpty
    password: str = Field(min_length=1, max_length=1024)


class CycleCreate(Request):
    name: NonEmpty
    preference_deadline: datetime
    time_zone: str

    @field_validator("preference_deadline")
    @classmethod
    def explicit_offset(cls, value):
        if value.utcoffset() is None:
            raise ValueError("A timezone offset is required")
        return value

    @field_validator("time_zone")
    @classmethod
    def valid_zone(cls, value):
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Use a valid IANA timezone name") from None
        return value


class Enrollment(Request):
    account_id: NonEmpty


class Proposal(Request):
    title: str = Field(min_length=5, max_length=200)
    abstract: str = Field(min_length=100, max_length=5000)
    keywords: list[str] = Field(min_length=1, max_length=10)

    @field_validator("title", "abstract")
    @classmethod
    def meaningful_text(cls, value):
        if not value.strip():
            raise ValueError("Text must not be blank")
        return value

    @field_validator("keywords")
    @classmethod
    def meaningful_keywords(cls, value):
        if any(not keyword.strip() for keyword in value):
            raise ValueError("Keywords must not be blank")
        return value


class SupervisorProfileUpdate(Request):
    research_areas: list[NonEmpty] = Field(min_length=1)
    publications_text: str = ""
    proposed_capacity: Capacity


class CapacityApproval(Request):
    capacity: Capacity


class Preferences(Request):
    supervisor_ids: list[NonEmpty] = Field(min_length=1, max_length=5)

    @field_validator("supervisor_ids")
    @classmethod
    def distinct_supervisors(cls, value):
        if len(value) != len(set(value)):
            raise ValueError("Supervisor IDs must be distinct")
        return value


class RankingPolicy(Request):
    topic_weight: float = Field(ge=0, le=1)
    preference_weight: float = Field(ge=0, le=1)
    gpa_weight: float = Field(default=0, ge=0, le=1)
    gpa_enabled: bool = False

    @field_validator("gpa_weight")
    @classmethod
    def gpa_disabled(cls, value):
        if value != 0:
            raise ValueError("GPA use requires an approved data source and scale")
        return value

    @field_validator("gpa_enabled")
    @classmethod
    def approval_required(cls, value):
        if value:
            raise ValueError("GPA use requires an approved data source and scale")
        return value


class RunRequest(Request):
    snapshot_id: NonEmpty | None = None
