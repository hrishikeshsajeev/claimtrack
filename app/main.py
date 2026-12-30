"""The web application: startup and endpoints."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import Claim, ClaimCreate, ClaimRead, ClaimUpdate

INDEX_PAGE = Path(__file__).parent / "static" / "index.html"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Code before yield runs at startup. Creates any missing tables."""
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="ClaimTrack", lifespan=lifespan)


@app.get("/health")
def health():
    """Confirms the web process is running. Does not check the database."""
    return {"status": "ok"}


@app.get("/")
def index():
    """Serve the web page."""
    return FileResponse(INDEX_PAGE)


@app.get("/api/claims", response_model=list[ClaimRead])
def list_claims(db: Session = Depends(get_db)):
    """Return all claims, newest first."""
    return db.scalars(select(Claim).order_by(Claim.id.desc())).all()


@app.post("/api/claims", response_model=ClaimRead, status_code=201)
def create_claim(data: ClaimCreate, db: Session = Depends(get_db)):
    """Save a new claim."""
    claim = Claim(**data.model_dump())
    db.add(claim)
    db.commit()
    return claim


@app.patch("/api/claims/{claim_id}", response_model=ClaimRead)
def update_claim_status(
    claim_id: int, data: ClaimUpdate, db: Session = Depends(get_db)
):
    """Change the status of an existing claim."""
    claim = db.get(Claim, claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    claim.status = data.status
    db.commit()
    return claim
