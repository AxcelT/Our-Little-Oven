from datetime import date, datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.models import Role, Stage


class LoginIn(BaseModel):
    name: str = Field(max_length=50)
    password: str = Field(max_length=256)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    role: Role


def check_text(value: str) -> str:
    if "\x00" in value:
        raise ValueError("Null characters are not allowed")
    return value


Title = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    AfterValidator(check_text),
]
Body = Annotated[str, StringConstraints(max_length=10_000), AfterValidator(check_text)]


class LoafIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title
    body: Body = ""
    stage: Stage = Stage.RECIPE
    happens_on: date | None = None


class LoafUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title | None = None
    body: Body | None = None
    stage: Stage | None = None
    happens_on: date | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("Nothing to update")
        for field in ("title", "body", "stage"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} can't be null")
        return self


class LoafOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    body: str
    stage: Stage
    happens_on: date | None
    author_id: int
    created_at: datetime
