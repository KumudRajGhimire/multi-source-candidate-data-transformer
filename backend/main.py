from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .api.routers import upload, candidates, config

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Candidate Data Pipeline API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For dev, restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(candidates.router, prefix="/api", tags=["Candidates"])
app.include_router(config.router, prefix="/api", tags=["Configuration"])

@app.get("/")
def read_root():
    return {"message": "Welcome to Candidate Pipeline API"}
