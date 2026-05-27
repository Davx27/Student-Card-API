from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

# Inicializamos la aplicación de FastAPI
app = FastAPI(
    title="Student Card API",
    description="Mini API para gestionar estudiantes",
    version="1.0.0"
)

# Definimos las reglas para crear un estudiante
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Nombre completo")
    email: EmailStr = Field(..., description="Correo electrónico")
    program: str = Field(..., min_length=1, description="Programa de formación")
    active: bool = Field(..., description="Estado del estudiante")

# Este modelo incluye el ID automático que le dará la API
class Student(StudentCreate):
    id: int
    
    # 3. Base de datos simulada en memoria (Lista de estudiantes)
students = [
    {
        "id": 1,
        "name": "David Mendieta",
        "email": "david.mendieta@email.com",
        "program": "Análisis y Desarrollo de Software",
        "active": True
    },
    {
        "id": 2,
        "name": "Andrés Martínez",
        "email": "andres.martinez@email.com",
        "program": "Producción Multimedia",
        "active": False
    }
]

# 4. ENDPOINT 1: Consultar un estudiante por su ID
@app.get("/students/{id}", response_model=Student, status_code=status.HTTP_200_OK)
def get_student_by_id(id: int):
    # Recorremos la lista buscando si algún estudiante coincide con el ID de la URL
    for student in students:
        if student["id"] == id:
            return student
    
    # Si el ciclo termina y no encontró nada, lanzamos el error 404 exigido
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Student not found"
    )
    
    # 5. ENDPOINT 2: Registrar un nuevo estudiante
@app.post("/students", response_model=Student, status_code=status.HTTP_201_CREATED)
def create_student(student_data: StudentCreate):
    # Generamos un nuevo ID sumando 1 al ID del último estudiante (o 1 si la lista está vacía)
    new_id = students[-1]["id"] + 1 if students else 1
    
    # Convertimos los datos recibidos a un diccionario de Python y le asignamos su ID
    new_student = student_data.model_dump()
    new_student["id"] = new_id
    
    # Guardamos el nuevo estudiante en nuestra lista en memoria
    students.append(new_student)
    return new_student

# 6. ENDPOINT 3: Listar estudiantes filtrando por estado (Query Parameter)
@app.get("/students", response_model=list[Student], status_code=status.HTTP_200_OK)
def get_students(active: Optional[bool] = None):
    # Si el usuario pasa ?active=true o ?active=false, filtramos la lista
    if active is not None:
        filtered_students = [s for s in students if s["active"] == active]
        return filtered_students
    
    # Si no pasa ningún filtro, devolvemos toda la lista de estudiantes
    return students