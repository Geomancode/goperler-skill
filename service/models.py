from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class BeadJobRequest(BaseModel):
    source_image_url: str | None = None
    source_image_data_url: str | None = None
    sizes: list[Literal[52, 78]] = Field(default_factory=lambda: [52, 78], min_length=1, max_length=2)
    max_colors_52: int = Field(30, ge=4, le=30)
    max_colors_78: int = Field(40, ge=4, le=40)
    subject_type: Literal["person", "animal", "object", "food", "landscape"] = "person"
    portrait_view: Literal["front", "profile-left", "profile-right", "back"] = "front"
    notes: str = Field("", max_length=1200)

    @model_validator(mode="after")
    def exactly_one_source(self) -> "BeadJobRequest":
        if bool(self.source_image_url) == bool(self.source_image_data_url):
            raise ValueError("Provide exactly one of source_image_url or source_image_data_url.")
        self.sizes = sorted(set(self.sizes))
        return self


class JobRecord(BaseModel):
    id: str
    status: Literal["queued", "running", "succeeded", "failed"]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    request: BeadJobRequest | None
    download_token: str
    result: dict | None = None
    error: str | None = None
