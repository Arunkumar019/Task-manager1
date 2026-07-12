from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    username: str
    role_id: int

    model_config = ConfigDict(from_attributes=True)


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assigned_to: int


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: str
    assigned_to: int
    created_by: int
    created_at: datetime          # <-- CHANGED

    model_config = ConfigDict(from_attributes=True)


class TaskUpdate(BaseModel):
    status: str


class DocumentOut(BaseModel):
    id: int
    title: str
    file_name: str
    file_type: str
    content_preview: Optional[str] = None
    file_metadata: Optional[str] = None
    uploaded_by: int

    model_config = ConfigDict(from_attributes=True)


class SearchRequest(BaseModel):
    query: str


class SearchResult(BaseModel):
    document_id: int
    title: str
    score: float
    content_preview: Optional[str] = None


class AnalyticsOut(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    most_searched_queries: List[dict]