from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models import ActivityLog, User
from app.schemas import SearchRequest, SearchResult
from app.services.vector_search import VectorSearchService

router = APIRouter(prefix="/search", tags=["search"])
vector_service = VectorSearchService()


@router.post("", response_model=list[SearchResult])
def search_documents(payload: SearchRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    results = vector_service.search(payload.query)
    log = ActivityLog(user_id=current_user.id, action="Search", details=payload.query)
    db.add(log)
    db.commit()
    return results
