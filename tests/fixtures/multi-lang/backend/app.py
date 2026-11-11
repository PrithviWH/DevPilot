"""
Multi-language fixture backend API entry point.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="MultiLang API", version="0.1.0")

class Item(BaseModel):
    id: str
    name: str
    price: float

DATABASE = {}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/items", status_code=201)
def create_item(item: Item):
    if item.id in DATABASE:
        raise HTTPException(status_code=409, detail="Item already exists")
    DATABASE[item.id] = item.model_dump()
    return DATABASE[item.id]

@app.get("/items/{item_id}")
def get_item(item_id: str):
    if item_id not in DATABASE:
        raise HTTPException(status_code=404, detail="Item not found")
    return DATABASE[item_id]
