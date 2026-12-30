from typing import Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field


app = FastAPI(title="Hospital Patient Management API")


class PatientCreate(BaseModel):
	name: str = Field(..., min_length=1)
	age: int = Field(..., ge=0)
	gender: str = Field(..., min_length=1)
	contact: str = Field(..., min_length=1)
	diagnosis: str = Field(..., min_length=1)


class PatientUpdate(BaseModel):
	name: Optional[str] = Field(default=None, min_length=1)
	age: Optional[int] = Field(default=None, ge=0)
	gender: Optional[str] = Field(default=None, min_length=1)
	contact: Optional[str] = Field(default=None, min_length=1)
	diagnosis: Optional[str] = Field(default=None, min_length=1)


patients = {}
next_patient_id = 1


@app.post("/patients", status_code=status.HTTP_201_CREATED)
def register_patient(patient: PatientCreate):
	global next_patient_id
	patient_id = next_patient_id
	next_patient_id += 1

	patient_record = {"patient_id": patient_id, **patient.dict()}
	patients[patient_id] = patient_record
	return patient_record


@app.get("/patients")
def view_patients():
	return list(patients.values())


@app.get("/patients/{patient_id}")
def search_patient(patient_id: int):
	patient = patients.get(patient_id)
	if patient is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
	return patient


@app.put("/patients/{patient_id}")
def update_patient(patient_id: int, updates: PatientUpdate):
	patient = patients.get(patient_id)
	if patient is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")

	patient.update(updates.dict(exclude_unset=True))
	return patient


@app.delete("/patients/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(patient_id: int):
	if patient_id not in patients:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
	del patients[patient_id]
	return Response(status_code=status.HTTP_204_NO_CONTENT)


def main():
	uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
	main()
