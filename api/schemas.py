"""Request validation for the crowd assessment API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator


class ZoneReading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    zone: str = Field(min_length=1, max_length=120)
    estimated_count: StrictInt = Field(ge=0)
    max_capacity: StrictInt = Field(gt=0)
    recorded_at: datetime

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
