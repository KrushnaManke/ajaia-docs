from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from markdown_it import MarkdownIt
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..models import Document
from ..routes.documents import serialize_document
from .dependencies import database_session

router = APIRouter(prefix="/documents", tags=["uploads"])
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MARKDOWN = MarkdownIt("commonmark", {"linkify": False, "html": False})


def _inline_content(inline_token) -> list[dict]:
    result: list[dict] = []
    mark_stack: list[dict] = []
    for token in inline_token.children or []:
        if token.type.endswith("_open"):
            mark_type = {
                "strong": "bold",
                "em": "italic",
                "s": "strike",
                "code": "code",
            }.get(token.tag)
            if token.tag == "a":
                mark_stack.append({"type": "link", "attrs": {"href": token.attrGet("href") or ""}})
            elif mark_type:
                mark_stack.append({"type": mark_type})
        elif token.type.endswith("_close"):
            mark_type = {
                "strong": "bold",
                "em": "italic",
                "s": "strike",
                "code": "code",
            }.get(token.tag)
            if token.tag == "a" or mark_type:
                if mark_stack:
                    mark_stack.pop()
        elif token.type in {"text", "code_inline", "html_inline"}:
            if token.content:
                result.append({"type": "text", "text": token.content, **({"marks": list(mark_stack)} if mark_stack else {})})
        elif token.type in {"softbreak", "hardbreak"}:
            result.append({"type": "text", "text": "\n"})
    return result


def markdown_to_tiptap(markdown: str) -> dict:
    tokens = MARKDOWN.parse(markdown)
    root = {"type": "doc", "content": []}
    stack = [root]
    for token in tokens:
        if token.type == "inline":
            stack[-1].setdefault("content", []).extend(_inline_content(token))
        elif token.type in {"fence", "code_block"}:
            stack[-1].setdefault("content", []).append({
                "type": "codeBlock",
                "content": [{"type": "text", "text": token.content.rstrip("\n")}] if token.content else [],
            })
        elif token.type == "hr":
            stack[-1].setdefault("content", []).append({"type": "horizontalRule"})
        elif token.nesting == 1:
            node_type = {
                "paragraph_open": "paragraph",
                "heading_open": "heading",
                "bullet_list_open": "bulletList",
                "ordered_list_open": "orderedList",
                "list_item_open": "listItem",
                "blockquote_open": "blockquote",
            }.get(token.type)
            if node_type:
                node = {"type": node_type, "content": []}
                if token.type == "heading_open":
                    node["attrs"] = {"level": int(token.tag[-1])}
                elif token.type == "ordered_list_open":
                    start = token.attrGet("start")
                    node["attrs"] = {"start": int(start) if start else 1}
                stack[-1].setdefault("content", []).append(node)
                stack.append(node)
        elif token.nesting == -1:
            if len(stack) > 1:
                stack.pop()
    return root


def _plain_text_document(text: str) -> dict:
    paragraphs = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return {
        "type": "doc",
        "content": [{"type": "paragraph", "content": [{"type": "text", "text": line}]} if line else {"type": "paragraph"} for line in paragraphs],
    }


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(database_session),
):
    user = get_current_user(request, db)
    filename = (file.filename or "").strip()
    extension = filename.rpartition(".")[2].lower()
    if extension not in {"txt", "md"}:
        raise HTTPException(status_code=415, detail="Only .txt and .md files are supported")
    raw = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds the 2 MB upload limit")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must contain valid UTF-8 text")

    content = markdown_to_tiptap(text) if extension == "md" else _plain_text_document(text)
    title = filename.rpartition(".")[0][:200] or "Untitled document"
    document = Document(title=title, content=content, owner_id=user.id)
    db.add(document)
    db.commit()
    db.refresh(document)
    return serialize_document(document, "owner")
