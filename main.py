from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database import get_db
from service import delete_student_service

app = FastAPI()


@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    deleted_student = delete_student_service(db, student_id)

    return {
        "message": "Xóa học viên thành công",
        "data": deleted_student
    }
