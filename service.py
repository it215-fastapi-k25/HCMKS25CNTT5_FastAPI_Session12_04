from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models import StudentModel


def find_student_by_id(db: Session, student_id: int):
    """Tim hoc vien theo id, tra ve None neu khong ton tai."""
    return db.query(StudentModel).filter(StudentModel.id == student_id).first()


def delete_student_service(db: Session, student_id: int):
    
    student = find_student_by_id(db, student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Học viên không tồn tại trong hệ thống"
        )

    deleted_student_info = {
        "id": student.id,
        "full_name": student.full_name,
        "email": student.email
    }

    db.delete(student)

    db.commit()

    return deleted_student_info
