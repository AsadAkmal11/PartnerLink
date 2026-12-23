from datetime import datetime
from typing import Annotated, Literal

import base64
import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

# Trimmed before the length check, so a value made only of spaces is rejected.
NameStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
DepartmentStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=160)]
TitleStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=4, max_length=160)]
SummaryStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=4000)]

_AVATAR_RE = re.compile(r"^data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/]+=*)$")
MAX_AVATAR_BYTES = 300 * 1024


def check_avatar(value: str | None) -> str | None:
    """Accept a small PNG/JPEG/WebP data URL; "" clears the photo."""
    if value is None or value == "":
        return value
    match = _AVATAR_RE.match(value)
    if not match:
        raise ValueError("Profile photo must be a PNG, JPEG or WebP image")
    try:
        raw = base64.b64decode(match.group(2), validate=True)
    except ValueError as exc:
        raise ValueError("Profile photo is not valid image data") from exc
    if len(raw) > MAX_AVATAR_BYTES:
        raise ValueError("Profile photo is too large (300 KB max)")
    return value


class AvatarMixin(BaseModel):
    avatar: str | None = None

    @field_validator("avatar")
    @classmethod
    def _avatar(cls, value: str | None) -> str | None:
        return check_avatar(value)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DeleteAccountRequest(BaseModel):
    password: str = Field(min_length=1)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class StudentRegisterRequest(AvatarMixin):
    name: NameStr
    email: EmailStr
    password: str = Field(min_length=8)
    program: str | None = None
    cgpa: float | None = Field(default=None, ge=0, le=4)


class ProfessorRegisterRequest(AvatarMixin):
    name: NameStr
    email: EmailStr
    password: str = Field(min_length=8)
    department: DepartmentStr
    domain_ids: list[str] = Field(default_factory=list)


class DomainOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    kind: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    name: str
    role: Literal["student", "professor", "admin"]
    avatar: str | None = None
    created_at: datetime


class StudentProfileOut(BaseModel):
    id: str
    user_id: str
    name: str
    email: EmailStr
    avatar: str | None = None
    cgpa: float | None
    program: str | None
    bio: str | None
    primary_domain: DomainOut | None
    skills: list[DomainOut]
    desired_domains: list[DomainOut]


class StudentProfileUpdate(AvatarMixin):
    name: NameStr | None = None
    cgpa: float | None = Field(default=None, ge=0, le=4)
    program: str | None = None
    bio: str | None = None
    primary_domain_id: str | None = None
    skill_ids: list[str] | None = None
    desired_domain_ids: list[str] | None = None


class ProjectProfessorOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    avatar: str | None = None
    department: str


class ProjectMemberOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    avatar: str | None = None
    program: str | None = None


class ProjectOut(BaseModel):
    id: str
    title: str
    summary: str
    team_size: int
    status: Literal["OPEN", "CLOSED"]
    domains: list[DomainOut]
    skills: list[DomainOut]
    professor: ProjectProfessorOut
    members: list[ProjectMemberOut] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ProjectCreate(BaseModel):
    title: TitleStr
    summary: SummaryStr
    team_size: int = Field(default=3, ge=1, le=6)
    domain_ids: list[str] = Field(default_factory=list)
    skill_ids: list[str] = Field(default_factory=list)


class ProjectUpdate(BaseModel):
    title: TitleStr | None = None
    summary: SummaryStr | None = None
    team_size: int | None = Field(default=None, ge=1, le=6)
    status: Literal["OPEN", "CLOSED"] | None = None
    domain_ids: list[str] | None = None
    skill_ids: list[str] | None = None


class ProfessorProfileOut(BaseModel):
    id: str
    user_id: str
    name: str
    email: EmailStr
    avatar: str | None = None
    department: str
    bio: str | None
    domains: list[DomainOut]
    approval_status: Literal["PENDING", "APPROVED", "REJECTED"]
    approval_note: str | None = None
    projects: list[ProjectOut] = Field(default_factory=list)


class ProfessorProfileUpdate(AvatarMixin):
    name: NameStr | None = None
    department: DepartmentStr | None = None
    bio: str | None = None
    domain_ids: list[str] | None = None


class MeResponse(BaseModel):
    user: UserOut
    student: StudentProfileOut | None = None
    professor: ProfessorProfileOut | None = None


class MatchRecommendation(BaseModel):
    student: StudentProfileOut
    similarity_score: float


class ApprovalOut(BaseModel):
    id: str
    professor_id: str
    professor_name: str
    professor_email: EmailStr
    professor_avatar: str | None = None
    department: str
    domains: list[DomainOut]
    status: Literal["PENDING", "APPROVED", "REJECTED"]
    admin_id: str | None
    acted_at: datetime | None
    note: str | None
    created_at: datetime


class ApprovalActionRequest(BaseModel):
    note: str | None = None


class MessageOut(BaseModel):
    message: str
