from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Student Management App")


class Student(BaseModel):
    name: str
    age: int
    email: str
    course: Optional[str] = "General"


students = {
    1: {"name": "John", "age": 22, "email": "john@gmail.com", "course": "AI"},
    2: {"name": "David", "age": 23, "email": "david@gmail.com", "course": "Data Science"},
    3: {"name": "Smith", "age": 24, "email": "smith@gmail.com", "course": "Cloud"},
}


@app.get("/")
def home():
    return {"message": "Welcome to Student Management App"}


@app.get("/students")
def get_students():
    return students


@app.get("/students/{student_id}")
def get_student(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"student_id": student_id, "student_details": students[student_id]}


@app.post("/students")
def add_student(student_id: int, student: Student):
    if student_id in students:
        raise HTTPException(status_code=409, detail="Student already exists")
    students[student_id] = student.model_dump()
    return {"message": "Student added successfully", "student_id": student_id, "student_details": student}


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    students[student_id] = student.model_dump()
    return {"message": "Student updated successfully", "student_id": student_id, "student_details": student}


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    del students[student_id]
    return {"message": "Student deleted successfully", "student_id": student_id}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
