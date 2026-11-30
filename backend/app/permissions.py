from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Document, DocumentShare, User


def document_role(db: Session, document: Document, user: User) -> str | None:
    if document.owner_id == user.id:
        return "owner"
    share = db.scalar(
        select(DocumentShare).where(
            DocumentShare.document_id == document.id,
            DocumentShare.user_id == user.id,
        )
    )
    return share.role if share else None


def get_accessible_document(db: Session, document_id: int, user: User, *, write: bool = False) -> tuple[Document, str]:
    document = db.get(Document, document_id)
    role = document_role(db, document, user) if document else None
    if document is None or role is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if write and role not in {"owner", "editor"}:
        raise HTTPException(status_code=403, detail="Editor access required")
    return document, role


def get_owned_document(db: Session, document_id: int, user: User) -> Document:
    document = db.get(Document, document_id)
    if document is None or document.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return document
