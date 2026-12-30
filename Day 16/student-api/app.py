import os
from typing import Optional
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError
from azure.data.tables import TableServiceClient, UpdateMode
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Student API (Simulated Azure Table Storage via floci-azure)")

def _build_table_client():
    env_conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    candidates = [env_conn] if env_conn else [
        "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;"
        "AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;"
        f"TableEndpoint=http://{host}:4577/devstoreaccount1-table;"
        for host in ("floci-azure", "host.docker.internal", "172.17.0.1", "localhost")
    ]
    for conn in candidates:
        try:
            svc = TableServiceClient.from_connection_string(conn_str=conn)
            client = svc.create_table_if_not_exists(table_name="students")
            return client
        except Exception:
            continue
    raise RuntimeError("Could not connect to Floci Table Storage on any endpoint.")


table_client = _build_table_client()

PARTITION_KEY = "student"


class Student(BaseModel):
    name: str
    age: int
    email: str


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    dept: Optional[str] = None


DEFAULT_STUDENTS = [
    {"PartitionKey": PARTITION_KEY, "RowKey": "1", "name": "John", "age": 22, "email": "john@gmail.com"},
    {"PartitionKey": PARTITION_KEY, "RowKey": "2", "name": "David", "age": 23, "email": "david@gmail.com"},
    {"PartitionKey": PARTITION_KEY, "RowKey": "3", "name": "Smith", "age": 24, "email": "smith@gmail.com"},
]

for entity in DEFAULT_STUDENTS:
    try:
        table_client.create_entity(entity=entity)
    except ResourceExistsError:
        pass


@app.get("/")
def home():
    return {
        "message": "Welcome to FastAPI with Simulated Azure Table Storage (floci-azure)",
        "table": "students",
    }


@app.get("/students")
def get_students():
    entities = list(table_client.list_entities())
    return [
        {
            "student_id": int(e["RowKey"]),
            "name": e["name"],
            "age": e["age"],
            "email": e["email"],
        }
        for e in entities
    ]


@app.get("/students/{student_id}")
def get_student(student_id: int):
    try:
        e = table_client.get_entity(partition_key=PARTITION_KEY, row_key=str(student_id))
        return {
            "student_id": student_id,
            "student_details": {"name": e["name"], "age": e["age"], "email": e["email"]},
        }
    except ResourceNotFoundError:
        raise HTTPException(status_code=404, detail="Student not found")


@app.post("/students")
def add_student(student_id: int, student: Student):
    entity = {"PartitionKey": PARTITION_KEY, "RowKey": str(student_id), **student.model_dump()}
    try:
        table_client.create_entity(entity=entity)
        return {
            "message": "Student added successfully",
            "student_id": student_id,
            "student_details": student,
        }
    except ResourceExistsError:
        raise HTTPException(status_code=409, detail="Student already exists")


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    try:
        table_client.get_entity(partition_key=PARTITION_KEY, row_key=str(student_id))
    except ResourceNotFoundError:
        raise HTTPException(status_code=404, detail="Student not found")

    entity = {"PartitionKey": PARTITION_KEY, "RowKey": str(student_id), **student.model_dump()}
    table_client.update_entity(mode=UpdateMode.REPLACE, entity=entity)
    return {
        "message": "Student updated successfully",
        "student_id": student_id,
        "student_details": student,
    }


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    try:
        table_client.get_entity(partition_key=PARTITION_KEY, row_key=str(student_id))
        table_client.delete_entity(partition_key=PARTITION_KEY, row_key=str(student_id))
        return {"message": "Student deleted successfully", "student_id": student_id}
    except ResourceNotFoundError:
        raise HTTPException(status_code=404, detail="Student not found")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
