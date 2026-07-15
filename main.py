from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import schemas, crud

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course Enrollment API")

@app.post("/enrollments", response_model=schemas.EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def create_enrollment(enrollment: schemas.EnrollmentCreate, db: Session = Depends(get_db)):
    return crud.create_enrollment(db=db, enrollment=enrollment)

@app.get("/students/{student_id}/courses", response_model=schemas.StudentCoursesResponse)
def get_student_courses(student_id: int, db: Session = Depends(get_db)):
    return crud.get_student_courses(db=db, student_id=student_id)
