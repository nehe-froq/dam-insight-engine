from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes_search, routes_indexer, routes_feedback

app = FastAPI(title="Hybrid DAM Backend")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api import routes_init

app.include_router(routes_init.router, prefix="/api", tags=["Init"])
app.include_router(routes_indexer.router, prefix="/api", tags=["Index"])
app.include_router(routes_search.router, prefix="/api", tags=["Search"])
app.include_router(routes_feedback.router, prefix="/api", tags=["Feedback"])

@app.get("/")
def home():
    return {"message": "Hybrid DAM Backend is running"}
