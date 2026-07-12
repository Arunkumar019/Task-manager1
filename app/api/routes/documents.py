import json
import os
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.database import get_db
from app.models import ActivityLog, Document, User
from app.schemas import DocumentOut
from app.services.vector_search import VectorSearchService
from app.config import settings

router = APIRouter(prefix="/documents", tags=["documents"])
vector_service = VectorSearchService()


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Document).order_by(Document.created_at.desc()).all()


@router.post("", response_model=DocumentOut, dependencies=[Depends(require_admin)])
def upload_document(
    title: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / file.filename
    with file_path.open("wb") as handle:
        handle.write(file.file.read())

    content = ""
    if file.filename.lower().endswith(".txt"):
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    elif file.filename.lower().endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(str(file_path))
        content = "\n".join(page.extract_text() or "" for page in reader.pages)

    document = Document(
        title=title,
        file_name=file.filename,
        file_type=file.content_type or "application/octet-stream",
        file_path=str(file_path),
        content_preview=content[:500],
        file_metadata=json.dumps({"size": os.path.getsize(file_path)}),
        uploaded_by=current_user.id,
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    vector_service.add_document(document.id, document.title, content)

    log = ActivityLog(user_id=current_user.id, action="Document Upload", details=f"Uploaded {file.filename}")
    db.add(log)
    db.commit()
    return document
