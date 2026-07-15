from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models, schemas

def create_enrollment(db: Session, enrollment: schemas.EnrollmentCreate):
    student = db.query(models.Student).filter(models.Student.id == enrollment.student_id).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    course = db.query(models.Course).filter(models.Course.id == enrollment.course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    if student.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Student is not active")

    if course.status != "OPEN":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Course is not open")

    existing_enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == enrollment.student_id,
        models.Enrollment.course_id == enrollment.course_id
    ).first()
    if existing_enrollment:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Student is already enrolled in this course")

    current_enrollments_count = db.query(models.Enrollment).filter(models.Enrollment.course_id == enrollment.course_id).count()
    if current_enrollments_count >= course.max_students:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Course has reached maximum capacity")

    db_enrollment = models.Enrollment(student_id=enrollment.student_id, course_id=enrollment.course_id)
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment

def get_student_courses(db: Session, student_id: int):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    courses = [enrollment.course for enrollment in student.enrollments]
    
    return {
        "student_id": student.id,
        "full_name": student.full_name,
        "courses": courses
    }
