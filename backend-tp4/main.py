from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import mysql.connector
from typing import List

app = FastAPI()

# CORS para que React pueda conectarse
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conexión a MySQL
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3307,
        user="root",
        password="root",
        database="utn_db"
    )

# Modelo
class Participante(BaseModel):
    nombre: str
    email: str
    edad: str
    pais: str
    modalidad: str
    tecnologias: List[str]
    nivel: str
    aceptaTerminos: bool

# Crear tabla al iniciar
@app.on_event("startup")
def crear_tabla():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS participantes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100),
            email VARCHAR(100),
            edad VARCHAR(10),
            pais VARCHAR(50),
            modalidad VARCHAR(50),
            tecnologias VARCHAR(255),
            nivel VARCHAR(50),
            aceptaTerminos BOOLEAN
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

# GET - obtener todos
@app.get("/participantes")
def obtener_participantes():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM participantes")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for row in rows:
        row["tecnologias"] = row["tecnologias"].split(",") if row["tecnologias"] else []
    return rows

# POST - crear uno
@app.post("/participantes")
def crear_participante(p: Participante):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO participantes (nombre, email, edad, pais, modalidad, tecnologias, nivel, aceptaTerminos)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (p.nombre, p.email, p.edad, p.pais, p.modalidad, ",".join(p.tecnologias), p.nivel, p.aceptaTerminos))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return {"id": new_id, **p.dict()}

# DELETE - eliminar por id
@app.delete("/participantes/{id}")
def eliminar_participante(id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM participantes WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"mensaje": "Eliminado correctamente"}