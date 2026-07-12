from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models import ActivityLog, Task, User
from app.schemas import AnalyticsOut

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("", response_model=AnalyticsOut)
def analytics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total_tasks = db.query(Task).count()
    completed_tasks = db.query(Task).filter(Task.status == "Completed").count()
    pending_tasks = db.query(Task).filter(Task.status != "Completed").count()
    most_searched_queries = (
        db.query(ActivityLog.details, func.count(ActivityLog.id).label("count"))
        .filter(ActivityLog.action == "Search")
        .group_by(ActivityLog.details)
        .order_by(func.count(ActivityLog.id).desc())
        .limit(5)
        .all()
    )
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "most_searched_queries": [{"query": row[0], "count": row[1]} for row in most_searched_queries],
    }
