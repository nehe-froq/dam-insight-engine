from fastapi import FastAPI
from app.api import routes_search, routes_indexer, routes_feedback

app = FastAPI(title="Hybrid DAM Backend")

app.include_router(routes_indexer.router, prefix="/api", tags=["Index"])
app.include_router(routes_search.router, prefix="/api", tags=["Search"])
app.include_router(routes_feedback.router, prefix="/api", tags=["Feedback"])

@app.get("/")
def home():
    return {"message": "Hybrid DAM Backend is running"}
