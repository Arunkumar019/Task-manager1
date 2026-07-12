from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analytics import router as analytics_router
from app.api.routes.auth import router as auth_router
from app.api.routes.documents import router as documents_router
from app.api.routes.search import router as search_router
from app.api.routes.tasks import router as tasks_router
from app.database import Base, engine
from app.models import ActivityLog, Document, Role, Task, User
from app.seed import seed_data


app = FastAPI(title="Task & Knowledge Management System")


@app.on_event("startup")
def startup_event():
    try:
        Base.metadata.create_all(bind=engine)
        seed_data()
    except Exception:
        pass
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(documents_router)
app.include_router(search_router)
app.include_router(analytics_router)


@app.get("/health")
def health():
    return {"status": "ok"}
