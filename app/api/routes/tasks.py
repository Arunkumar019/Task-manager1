from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.database import get_db
from app.models import ActivityLog, Task, User
from app.schemas import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: Optional[str] = Query(None),
    assigned_to: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Task)
    if status:
        query = query.filter(Task.status == status)
    if assigned_to is not None:
        query = query.filter(Task.assigned_to == assigned_to)
    if current_user.role_id != 1:
        query = query.filter(Task.assigned_to == current_user.id)
    tasks = query.order_by(Task.created_at.desc()).all()
    return tasks


@router.post("", response_model=TaskOut, dependencies=[Depends(require_admin)])
@router.post("", response_model=TaskOut, dependencies=[Depends(require_admin)])
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = Task(
        title=payload.title,
        description=payload.description,
        assigned_to=payload.assigned_to,
        created_by=current_user.id,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    log = ActivityLog(
        user_id=current_user.id,
        action="Task Create",
        details=f"Created task {task.title}",
    )
    db.add(log)
    db.commit()

    db.refresh(task)

    return task

@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role_id != 1 and task.assigned_to != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")
    task.status = payload.status
    task.updated_at = task.updated_at
    db.commit()
    db.refresh(task)

    log = ActivityLog(user_id=current_user.id, action="Task Update", details=f"Updated task {task.title} to {payload.status}")
    db.add(log)
    db.commit()
    return task
