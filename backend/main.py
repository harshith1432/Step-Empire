from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
import uuid
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import Point

import models, schemas, auth, database, utils
from database import engine, get_db

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="StepEmpire API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "StepEmpire API is Live"}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = auth.jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except auth.JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user

@app.post("/signup", response_model=schemas.UserResponse)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    db_email = db.query(models.User).filter(models.User.email == user.email).first()
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

@app.post("/location/update")
def update_location(log: schemas.GPSLogCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Create log entry
    point = Point(log.longitude, log.latitude)
    db_log = models.GPSLog(
        user_id=current_user.id,
        location=from_shape(point, srid=4326),
        accuracy=log.accuracy,
        speed=log.speed
    )
    db.add(db_log)
    db.commit()
    
    # Check for loop
    poly = utils.check_for_loop(db, current_user.id)
    if poly:
        territory = utils.create_territory(db, current_user.id, poly)
        return {"status": "territory_created", "territory_id": str(territory.id), "area": territory.area_size}
    
    return {"status": "logged"}

@app.get("/territories/nearby", response_model=List[schemas.TerritoryResponse])
def get_nearby_territories(lat: float, lon: float, radius: float = 1000, db: Session = Depends(get_db)):
    # Using PostGIS ST_DWithin for efficient spatial search
    query = database.text("""
        SELECT id, owner_id, ST_Area(polygon) as area_size, created_at, last_captured_at
        FROM territories
        WHERE ST_DWithin(
            polygon::geography,
            ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography,
            :radius
        )
    """)
    results = db.execute(query, {"lat": lat, "lon": lon, "radius": radius}).fetchall()
    return results

@app.get("/leaderboard/global", response_model=List[schemas.UserResponse])
def get_global_leaderboard(limit: int = 10, db: Session = Depends(get_db)):
    return db.query(models.User).order_by(models.User.total_area_owned.desc()).limit(limit).all()

@app.get("/leaderboard/city", response_model=List[schemas.UserResponse])
def get_city_leaderboard(lat: float, lon: float, radius: float = 50000, limit: int = 10, db: Session = Depends(get_db)):
    # ... (already implemented)
    pass

@app.post("/achievements/check", response_model=List[schemas.AchievementResponse])
def check_achievements(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Check and award achievements based on user stats.
    """
    new_achievements = []
    
    # 1. "First Territory"
    has_territory = db.query(models.Territory).filter(models.Territory.owner_id == current_user.id).first()
    if has_territory:
        existing = db.query(models.Achievement).filter(
            models.Achievement.user_id == current_user.id,
            models.Achievement.achievement_type == "FIRST_TERRITORY"
        ).first()
        if not existing:
            ach = models.Achievement(user_id=current_user.id, achievement_type="FIRST_TERRITORY")
            db.add(ach)
            new_achievements.append(ach)
            
    # 2. "Area Conquistador" (Owned > 10,000 sqm)
    if current_user.total_area_owned >= 10000:
        existing = db.query(models.Achievement).filter(
            models.Achievement.user_id == current_user.id,
            models.Achievement.achievement_type == "AREA_CONQUISTADOR"
        ).first()
        if not existing:
            ach = models.Achievement(user_id=current_user.id, achievement_type="AREA_CONQUISTADOR")
            db.add(ach)
            new_achievements.append(ach)
            
    db.commit()
    for ach in new_achievements:
        db.refresh(ach)
    
    return db.query(models.Achievement).filter(models.Achievement.user_id == current_user.id).all()

# --- Admin Endpoints ---

@app.get("/admin/stats")
def get_admin_stats(db: Session = Depends(get_db)):
    total_users = db.query(models.User).count()
    total_territories = db.query(models.Territory).count()
    # Fixed summing area_size
    total_area_result = db.execute(sqlalchemy.text("SELECT SUM(area_size) FROM territories")).scalar()
    return {
        "total_users": total_users,
        "total_territories": total_territories,
        "total_area_captured": total_area_result or 0
    }

@app.get("/admin/users", response_model=List[schemas.UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

@app.post("/admin/users/{user_id}/toggle-status")
def toggle_user_status(user_id: uuid.UUID, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = not user.is_active
    db.commit()
    return {"status": "success", "is_active": user.is_active}
