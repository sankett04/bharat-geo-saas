from fastapi import FastAPI, Depends, HTTPException, Security, status
from fastapi.security.api_key import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from backend import database, schemas # schemas defines your JSON structure

app = FastAPI(title="Bharat Geo-SaaS API")

# --- 1. Security & CORS ---
# In production, you will fetch valid keys from a 'Clients' table in your DB
API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to client domains
    allow_methods=["GET"],
    allow_headers=["*"],
)

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 2. Hierarchical Endpoints ---

@app.get("/v1/states")
def list_states(db: Session = Depends(get_db)):
    """Returns all Indian states."""
    return db.query(database.State).all()

@app.get("/v1/districts/{state_code}")
def get_districts_by_state(state_code: str, db: Session = Depends(get_db)):
    """Used for the second drop-down in a form."""
    state = db.query(database.State).filter(database.State.code == state_code).first()
    if not state:
        raise HTTPException(status_code=404, detail="State not found")
    return db.query(database.District).filter(database.District.stateId == state.id).all()

@app.get("/v1/sub-districts/{district_code}")
def get_subdistricts(district_code: str, db: Session = Depends(get_db)):
    """Used for the third drop-down."""
    dist = db.query(database.District).filter(database.District.code == district_code).first()
    return db.query(database.SubDistrict).filter(database.SubDistrict.districtId == dist.id).all()

# --- 3. Autocomplete / Search (The Performance Winner) ---

@app.get("/v1/autocomplete/village")
def autocomplete_village(q: str, limit: int = 10, db: Session = Depends(get_db)):
    """
    Core feature for B2B autocomplete. 
    Optimized to return Village, Sub-District, District, and State in one string.
    """
    if len(q) < 3:
        return []
        
    # Search logic with ILIKE for partial matching
    results = db.query(database.Village).filter(
        database.Village.name.ilike(f"{q}%")
    ).limit(limit).all()
    
    return results



@app.get("/v1/search", response_model=List[schemas.VillageDetail])
def search_villages(q: str, db: Session = Depends(get_db)):
    if len(q) < 3:
        return []

    # The labels here MUST match VillageDetail fields exactly
    results = db.query(
        database.Village.name.label("village_name"),
        database.SubDistrict.name.label("sub_district_name"),
        database.District.name.label("district_name"),
        database.State.name.label("state_name")
    ).join(database.SubDistrict, database.Village.subDistrictId == database.SubDistrict.id)\
     .join(database.District, database.SubDistrict.districtId == database.District.id)\
     .join(database.State, database.District.stateId == database.State.id)\
     .filter(database.Village.name.ilike(f"{q}%"))\
     .limit(10).all()
    
    return results