from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="API de Tareas")


class TareaCrear(BaseModel):
    titulo: str
    completada: bool = False


class Tarea(TareaCrear):
    id: int


tareas: list[Tarea] = []
siguiente_id = 1


@app.get("/")
async def inicio():
    return {"mensaje": "API funcionando"}


@app.get("/tareas", response_model=list[Tarea])
async def listar_tareas():
    return tareas


@app.post("/tareas", response_model=Tarea, status_code=201)
async def crear_tarea(tarea_in: TareaCrear):
    global siguiente_id
    nueva_tarea = Tarea(id=siguiente_id, **tarea_in.model_dump())
    siguiente_id += 1
    tareas.append(nueva_tarea)
    return nueva_tarea


@app.get("/tareas/{tarea_id}", response_model=Tarea)
async def obtener_tarea(tarea_id: int):
    for tarea in tareas:
        if tarea.id == tarea_id:
            return tarea
    raise HTTPException(status_code=404, detail="Tarea no encontrada")
