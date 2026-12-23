from fastapi import FastAPI
from fastapi import HTTPException

SERVICES = [
    {"id": 1, "name": "Pipe repair",        "category": "plumbing",   "city": "Pune",   "price": 499},
    {"id": 2, "name": "Fan installation",   "category": "electrical", "city": "Pune",   "price": 299},
    {"id": 3, "name": "Deep home cleaning", "category": "cleaning",   "city": "Mumbai", "price": 2499},
    {"id": 4, "name": "AC servicing",       "category": "electrical", "city": "Mumbai", "price": 699},
]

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
    
