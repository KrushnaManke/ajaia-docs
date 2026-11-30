from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..models import Document, DocumentShare, utc_now
from ..permissions import document_role, get_accessible_document
from ..schemas import DocumentCreate, DocumentRead, DocumentUpdate
from .dependencies import database_session

router = APIRouter(prefix="/documents", tags=["documents"])


def serialize_document(document: Document, role: str) -> dict:
    return {
        "id": document.id,
        "title": document.title,
        "content": document.content,
        "owner_id": document.owner_id,
        "owner": document.owner,
        "role": role,
        "owner_name": document.owner.name,
        "permission": role,
        "created_at": document.created_at,
        "updated_at": document.updated_at,
    }


@router.get("", response_model=list[DocumentRead])
def list_documents(request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    owned = db.scalars(select(Document).where(Document.owner_id == user.id)).all()
    shared = db.scalars(
        select(Document)
        .join(DocumentShare, DocumentShare.document_id == Document.id)
        .where(DocumentShare.user_id == user.id)
    ).all()
    result = [serialize_document(document, "owner") for document in owned]
    result.extend(serialize_document(document, document_role(db, document, user) or "viewer") for document in shared)
    return sorted(result, key=lambda item: item["updated_at"], reverse=True)


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(payload: DocumentCreate, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    document = Document(title=payload.title, content=payload.content, owner_id=user.id)
    db.add(document)
    db.commit()
    db.refresh(document)
    return serialize_document(document, "owner")


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(document_id: int, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    document, role = get_accessible_document(db, document_id, user)
    return serialize_document(document, role)


@router.patch("/{document_id}", response_model=DocumentRead)
def update_document(document_id: int, payload: DocumentUpdate, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    document, role = get_accessible_document(db, document_id, user, write=True)
    if payload.title is not None:
        if role != "owner":
            raise HTTPException(status_code=403, detail="Only the owner can rename this document")
        document.title = payload.title
    if payload.content is not None:
        document.content = payload.content
    document.updated_at = utc_now()
    db.commit()
    db.refresh(document)
    return serialize_document(document, role)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    document, role = get_accessible_document(db, document_id, user, write=True)
    if role != "owner":
        raise HTTPException(status_code=403, detail="Only the owner can delete this document")
    db.delete(document)
    db.commit()
