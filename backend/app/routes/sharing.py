from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..models import DocumentShare, User
from ..permissions import get_owned_document
from ..schemas import ShareCreate, ShareRead
from .dependencies import database_session

router = APIRouter(tags=["sharing"])


def serialize_share(share: DocumentShare) -> dict:
    return {
        "id": share.id,
        "document_id": share.document_id,
        "user": share.user,
        "role": share.role,
        "user_id": share.user_id,
        "name": share.user.name,
        "email": share.user.email,
        "permission": share.role,
        "created_at": share.created_at,
    }


@router.post("/documents/{document_id}/share", response_model=ShareRead, status_code=status.HTTP_201_CREATED)
@router.post("/documents/{document_id}/shares", response_model=ShareRead, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def share_document(document_id: int, payload: ShareCreate, request: Request, db: Session = Depends(database_session)):
    current_user = get_current_user(request, db)
    document = get_owned_document(db, document_id, current_user)
    target = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    if target.id == document.owner_id:
        raise HTTPException(status_code=400, detail="The owner already has access")
    existing = db.scalar(
        select(DocumentShare).where(
            DocumentShare.document_id == document.id,
            DocumentShare.user_id == target.id,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Document is already shared with this user")
    permission = payload.permission or payload.role
    share = DocumentShare(document_id=document.id, user_id=target.id, role=permission)
    db.add(share)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Document is already shared with this user")
    db.refresh(share)
    return serialize_share(share)


@router.get("/documents/{document_id}/shares", response_model=list[ShareRead])
def list_shares(document_id: int, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    document = get_owned_document(db, document_id, user)
    shares = db.scalars(
        select(DocumentShare)
        .where(DocumentShare.document_id == document.id)
        .order_by(DocumentShare.created_at)
    ).all()
    return [serialize_share(share) for share in shares]


@router.delete("/documents/{document_id}/share/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_share(document_id: int, user_id: int, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    document = get_owned_document(db, document_id, user)
    share = db.scalar(
        select(DocumentShare).where(
            DocumentShare.document_id == document.id,
            DocumentShare.user_id == user_id,
        )
    )
    if share is None:
        raise HTTPException(status_code=404, detail="Share not found")
    db.delete(share)
    db.commit()


@router.delete("/shares/{share_id}", status_code=status.HTTP_204_NO_CONTENT, include_in_schema=False)
def revoke_share_by_id(share_id: int, request: Request, db: Session = Depends(database_session)):
    user = get_current_user(request, db)
    share = db.get(DocumentShare, share_id)
    if share is None or share.document.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Share not found")
    db.delete(share)
    db.commit()
