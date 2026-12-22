from fastapi import FastAPI
from pymongo import MongoClient
from pydantic import BaseModel
from fastapi import HTTPException
from bson import ObjectId

app = FastAPI()

client = MongoClient("mongodb://localhost:27017/")

db = client["student_db"]

students_collection = db["students"]

class Student(BaseModel):
    name:str
    email:str
    course:str

class StudentUpdate(BaseModel):
    name:str | None = None
    email:str | None = None
    course:str | None = None

def format_student(student):

    return{
        "id":str(student["_id"]),
        "name":student["name"],
        "email":student["email"],
        "course":student["course"],
    }

@app.get("/")
def home():
    return {
        "message":"main file running"
    }

@app.get("/health")
# def healthcheck():
#     return{
#         "status":"healthy",
#         "message":"FastAPI run successfully"
#     }

def database_check():
    try:
        client.admin.command("ping")

        return{
            "message":"MongoDB connected successfully"
        }
    
    except Exception as e:
        return{
            "message":"MongoDb connection failed",
            "error":str(e)
        }

@app.post("/students")
def create_student(student: Student):

    student_data = student.model_dump()

    result = students_collection.insert_one(student_data)

    return {
        "message": "Student created successfully",
        "student_id": str(result.inserted_id)
    }

@app.get("/students")
def get_students():

    students = students_collection.find()

    result = []

    for student in students:
        result.append(format_student(student))

    return result


@app.get("/students/{student_id}")
def get_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return format_student(student)

@app.put("/students/{student_id}")
def update_student(student_id: str, student: Student):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student_data = student.model_dump()

    result = students_collection.update_one(
        {"_id": ObjectId(student_id)},
        {"$set": student_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student details updated successfully"
    }

@app.patch("/students/{student_id}")
def patch_student(student_id: str, student: StudentUpdate):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    existing_student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if student.name is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"name": student.name}}
        )

    if student.email is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"email": student.email}}
        )

    if student.course is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"course": student.course}}
        )

    return {
        "message": "data updated successfully"
    }


@app.delete("/students/{student_id}")
def delete_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    result = students_collection.delete_one({
        "_id": ObjectId(student_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student data deleted successfully"
    }