from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str


class LoginResponse(UserRead):
    token: str


class LoginRequest(BaseModel):
    email: str
    password: str


class DocumentCreate(BaseModel):
    title: str = Field(default="Untitled document", min_length=1, max_length=200)
    content: dict[str, Any] = Field(default_factory=lambda: {"type": "doc", "content": []})


class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    content: Optional[dict[str, Any]] = None


class DocumentRead(BaseModel):
    id: int
    title: str
    content: dict[str, Any]
    owner_id: int
    owner: UserRead
    role: Literal["owner", "editor", "viewer"]
    owner_name: str
    permission: Literal["owner", "editor", "viewer"]
    created_at: datetime
    updated_at: datetime


class ShareCreate(BaseModel):
    email: str
    role: Literal["editor", "viewer"] = "editor"
    permission: Optional[Literal["editor", "viewer"]] = None


class ShareRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    document_id: int
    user: UserRead
    role: Literal["editor", "viewer"]
    user_id: int
    name: str
    email: str
    permission: Literal["editor", "viewer"]
    created_at: datetime
