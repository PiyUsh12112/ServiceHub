from fastapi import FastAPI,Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db
from fastapi import HTTPException
from pydantic import BaseModel,Field,ConfigDict
from enum import Enum
from database import get_db
from sqlalchemy import select
from database import Base, engine
from pwdlib import PasswordHash
import models

Base.metadata.create_all(bind=engine)

password_hasher = PasswordHash.recommended()

SERVICES = [
    {"id": 1, "name": "Pipe repair",        "category": "plumbing",   "city": "Pune",   "price": 499},
    {"id": 2, "name": "Fan installation",   "category": "electrical", "city": "Pune",   "price": 299},
    {"id": 3, "name": "Deep home cleaning", "category": "cleaning",   "city": "Mumbai", "price": 2499},
    {"id": 4, "name": "AC servicing",       "category": "electrical", "city": "Mumbai", "price": 699},
]

class ServiceCreate(BaseModel):
    name: str=Field(min_length=3,max_length=100)
    category: str
    city: str
    price: int=Field(gt=0)
class Role(str,Enum):
    customer="customer"
    provider="provider"
    admin="admin"

class ServiceUpdate(BaseModel):          # for PATCH: every field optional
    name: str | None = None
    price: int | None = None

class UserCreate(BaseModel):
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=8)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    name:str
    email:str
    role:Role

app = FastAPI(
    title="ServiceHub API",
    description="Home services marketplace",
    version="1.0.0"
)

@app.get("/db-check")
def check_database(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "result": result
    }

@app.get("/health")
def health_check():
    return{"status":"healthy"}

@app.get("/services/{service_id}")
def get_service(service_id:int):
    for s in SERVICES:
        if s["id"]==service_id:
            return s

    raise HTTPException(status_code=404,detail="service not found")

@app.get("/services")
def list_services(category:str | None=None,city:str | None=None ,max_price:int | None=None):
    if category:
        results=SERVICES
        results=[s for s in SERVICES if s["category"]==category]
    if city:
        results=[s for s in results if s["city"]==city]
    if max_price:
        results=[s for s in results if s["price"]<max_price]
    return results
    
@app.post("/services",status_code=201)
def create_service(service:ServiceCreate):
    new_id=max(s["id"] for s in SERVICES)+1
    next_id={"id":new_id,**service.model_dump()}
    SERVICES.append(next_id)
    return next_id

@app.patch("/services/{service_id}")
def update_services(service_id:int,changes:ServiceUpdate):
    for s in SERVICES:
        if s["id"]==service_id:
            s.update(changes.model_dump(exclude_unset=True))
            return s

    raise HTTPException(status_code=404, detail="Service not found")

@app.delete("/services/{service_id}",status_code=204)
def delete_sercice(service_id:int):
    for s in SERVICES:
        if s["id"]==service_id:
            SERVICES.remove(s)
            return
    raise HTTPException(status_code=404,detail="Service not found")

@app.post("/users", status_code=201, response_model=UserOut)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.scalar(
        select(models.User).where(models.User.email == user.email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    new_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=password_hasher.hash(user.password),
        role="customer"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.get("/user/{user_id}")
def user(user_id):
    for s in User:
        if s["id"]==user_id:
            return s

    raise HTTPException(status_code=404,detail="user not found")

@app.get("/db-check")
def check_database(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "result": result
    }
