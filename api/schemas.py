"""Request validation for the crowd assessment API."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ZoneReading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    zone: str = Field(min_length=1, max_length=120)
    estimated_count: Any = None
    max_capacity: Any = None
    recorded_at: Any = None

    @field_validator("zone")
    @classmethod
    def zone_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("zone must not be blank")
        return value


class AssessRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    readings: list[ZoneReading] = Field(min_length=1, max_length=500)


class RouteBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_node: str = Field(min_length=1, max_length=120)
    to_node: str = Field(min_length=1, max_length=120)


class RouteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_zone: str = Field(min_length=1, max_length=120)
    destination_exit: str | None = None
    unavailable_exits: list[str] = Field(default_factory=list)
    blocked_routes: list[RouteBlock] = Field(default_factory=list)


class IncidentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    zone: str = Field(min_length=1, max_length=120)
    severity: Literal["low", "medium", "high", "critical"]
    description: str = Field(min_length=1, max_length=2000)

    @field_validator("zone", "description")
    @classmethod
    def values_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Value must not be blank")
        return value
