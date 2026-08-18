import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.document import Document, DocumentExtraction
from app.core.config import get_settings
from app.documents.extractor import extract_text, analyze_document
from app.schemas.compliance import DocumentAnalysisOut

router = APIRouter(prefix="/api/documents", tags=["documents"])
settings = get_settings()
UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=DocumentAnalysisOut)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db),
                           user: User = Depends(get_current_user)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        raise HTTPException(status_code=400,
                             detail=f"Unsupported file type. Allowed: {settings.ALLOWED_UPLOAD_EXTENSIONS}")

    contents = await file.read()
    if len(contents) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_MB}MB limit")

    safe_name = f"{uuid.uuid4()}{ext}"
    path = os.path.join(UPLOAD_DIR, safe_name)
    with open(path, "wb") as f:
        f.write(contents)

    doc = Document(user_id=user.id, filename=file.filename, file_type=ext.strip("."), file_path=path)
    db.add(doc)
    db.commit()
    db.refresh(doc)

    try:
        text = extract_text(path)
    except Exception:
        text = ""

    analysis = analyze_document(text)

    extraction = DocumentExtraction(
        document_id=doc.id, document_type=analysis["document_type"],
        summary=analysis["summary"], extracted_text=text[:5000],
        important_dates=analysis["important_dates"], detected_obligations=analysis["detected_obligations"],
        action_items=analysis["action_items"], entities=analysis["entities"],
        risk_level=analysis["risk_level"], confidence=analysis["confidence"],
    )
    db.add(extraction)
    db.commit()

    return DocumentAnalysisOut(
        document_id=doc.id, filename=doc.filename, document_type=analysis["document_type"],
        summary=analysis["summary"], important_dates=analysis["important_dates"],
        detected_obligations=analysis["detected_obligations"], action_items=analysis["action_items"],
        entities=analysis["entities"], risk_level=analysis["risk_level"], confidence=analysis["confidence"],
    )


@router.get("")
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    docs = db.query(Document).filter(Document.user_id == user.id).order_by(
        Document.uploaded_at.desc()).all()
    out = []
    for d in docs:
        out.append({
            "id": d.id, "filename": d.filename, "file_type": d.file_type,
            "uploaded_at": d.uploaded_at.isoformat(),
            "risk_level": d.extraction.risk_level if d.extraction else None,
            "document_type": d.extraction.document_type if d.extraction else None,
        })
    return out


@router.post("/analyze/{document_id}", response_model=DocumentAnalysisOut)
def reanalyze(document_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    text = extract_text(doc.file_path)
    analysis = analyze_document(text)
    if doc.extraction:
        for k, v in analysis.items():
            setattr(doc.extraction, k if k != "important_dates" else "important_dates", v)
    db.commit()
    return DocumentAnalysisOut(document_id=doc.id, filename=doc.filename, **analysis)
