from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel

SERVICES = [
    {"id": 1, "name": "Pipe repair",        "category": "plumbing",   "city": "Pune",   "price": 499},
    {"id": 2, "name": "Fan installation",   "category": "electrical", "city": "Pune",   "price": 299},
    {"id": 3, "name": "Deep home cleaning", "category": "cleaning",   "city": "Mumbai", "price": 2499},
    {"id": 4, "name": "AC servicing",       "category": "electrical", "city": "Mumbai", "price": 699},
]

class ServiceCreate(BaseModel):
    name: str
    category: str
    city: str
    price: int

class ServiceUpdate(BaseModel):          # for PATCH: every field optional
    name: str | None = None
    price: int | None = None

app = FastAPI(
    title="ServiceHub API",
    description="Home services marketplace",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return{"status":"healthy"}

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
    return SERVICES
    
@app.post("/services")
def create_service(service:ServiceCreate):
    new_id=max(s["id"] for s in SERVICES)+1
    next_id={"id":new_id,**service.model_dump()}
    SERVICES.append(next_id)
    return next_id

@app.patch("/services"/{services_id})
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
