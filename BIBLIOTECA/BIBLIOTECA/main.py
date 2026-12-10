from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title="Cartelera y estantería")

BASE = Path(__file__).parent


class ItemIn(BaseModel):
    tipo: Literal["pelicula", "libro"]
    titulo: str = Field(min_length=1, max_length=120)
    autor: str = Field(min_length=1, max_length=80)  # director o autor
    anio: int = Field(ge=1800, le=2100)
    genero: str = Field(default="", max_length=40)
    visto: bool = False  # visto (película) o leído (libro)


class Item(ItemIn):
    id: int


items: dict[int, Item] = {}
siguiente_id = 1


@app.get("/api/items", response_model=list[Item])
def listar(tipo: Optional[Literal["pelicula", "libro"]] = None):
    datos = list(items.values())
    if tipo:
        datos = [i for i in datos if i.tipo == tipo]
    return datos


@app.get("/api/items/{item_id}", response_model=Item)
def obtener(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="No existe ese registro")
    return items[item_id]


@app.post("/api/items", response_model=Item, status_code=201)
def crear(datos: ItemIn):
    global siguiente_id
    item = Item(id=siguiente_id, **datos.model_dump())
    items[item.id] = item
    siguiente_id += 1
    return item


@app.put("/api/items/{item_id}", response_model=Item)
def actualizar(item_id: int, datos: ItemIn):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="No existe ese registro")
    item = Item(id=item_id, **datos.model_dump())
    items[item_id] = item
    return item


@app.delete("/api/items/{item_id}", status_code=204)
def eliminar(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="No existe ese registro")
    del items[item_id]


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(BASE / "static" / "index.html")


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")