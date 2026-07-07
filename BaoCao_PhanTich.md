# Báo cáo phân tích: Xử lý xóa học viên khỏi hệ thống

**Bài tập:** [Phân tích] 4. Xử lý xóa học viên khỏi hệ thống
**API:** `DELETE /students/{student_id}`

---

## Phần 1: Phân tích & Đề xuất đa giải pháp

### 1. Phân tích Input / Output

**Input**
- `student_id` lấy từ URL path, bắt buộc, kiểu `int`.
- Ví dụ: `DELETE /students/1`

**Output thành công** — status `200 OK`
```json
{
  "message": "Xóa học viên thành công",
  "data": {
    "id": 1,
    "full_name": "Nguyen Van A",
    "email": "vana@gmail.com"
  }
}
```

**Output thất bại** — status `404 Not Found`
```json
{
  "detail": "Học viên không tồn tại trong hệ thống"
}
```

### 2. Đề xuất 2 giải pháp

**Giải pháp 1 — Hard Delete (xóa vật lý)**

Dùng đúng cơ chế của SQLAlchemy ORM: tìm bản ghi bằng query, nếu tồn tại thì gọi
`db.delete(student)` rồi `db.commit()`. Bản ghi bị xóa **hoàn toàn và vĩnh viễn** khỏi
bảng `students` trong MySQL.

```python
def delete_student_service(db, student_id):
    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Học viên không tồn tại trong hệ thống")
    info = {"id": student.id, "full_name": student.full_name, "email": student.email}
    db.delete(student)
    db.commit()
    return info
```

**Giải pháp 2 — Soft Delete (xóa mềm / đánh dấu đã xóa)**

Thay vì xóa vật lý, thêm cột `is_deleted: Boolean` (mặc định `False`) vào bảng `students`.
Khi "xóa", chỉ cập nhật `is_deleted = True` và `db.commit()`. Bản ghi vẫn còn trong database,
nhưng các query khác (ví dụ `GET /students`) sẽ luôn lọc `WHERE is_deleted = False` để không
hiển thị học viên đã "xóa".

```python
def delete_student_service(db, student_id):
    student = db.query(StudentModel).filter(
        StudentModel.id == student_id,
        StudentModel.is_deleted == False
    ).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Học viên không tồn tại trong hệ thống")
    student.is_deleted = True
    db.commit()
    return {"id": student.id, "full_name": student.full_name, "email": student.email}
```

---

## Phần 2: So sánh & Lựa chọn

### 1. Bảng so sánh

| Tiêu chí | Giải pháp 1: Hard Delete | Giải pháp 2: Soft Delete |
|---|---|---|
| Độ dễ hiểu | Rất dễ hiểu, đúng nghĩa đen "xóa" | Cần hiểu thêm khái niệm cờ trạng thái, dễ gây nhầm cho người mới |
| Số lượng code cần viết | Ít — chỉ 1 lệnh `db.delete()` | Nhiều hơn — cần thêm cột `is_deleted`, sửa lại mọi query `SELECT` khác để lọc cờ này |
| Khả năng kiểm soát lỗi | Đơn giản, ít điểm lỗi phát sinh | Dễ sai sót nếu quên thêm điều kiện lọc `is_deleted = False` ở các API khác |
| Có kiểm tra học viên tồn tại không? | Có (bắt buộc query trước khi xóa) | Có (bắt buộc query trước khi cập nhật cờ) |
| Mức độ phù hợp với SQLAlchemy ORM | Rất phù hợp — `db.delete()` là API chuẩn của ORM | Không dùng `db.delete()`, thực chất là một API `UPDATE`, hơi "lệch" khỏi ngữ nghĩa DELETE |
| Khả năng tách logic vào Service | Dễ tách, logic gọn trong 1 hàm | Cũng tách được, nhưng logic phải lan sang các Service/API khác (đọc danh sách, tìm kiếm...) |
| Khả năng khôi phục dữ liệu | Không thể khôi phục (mất vĩnh viễn) | Có thể khôi phục dễ dàng (chỉ cần set lại `is_deleted = False`) |
| Ảnh hưởng tới dữ liệu liên quan (ví dụ điểm số, lịch sử học) | Có rủi ro vi phạm ràng buộc khóa ngoại nếu có bảng khác tham chiếu tới `student_id` | An toàn hơn — dữ liệu liên quan vẫn còn tham chiếu được |

### 2. Chốt lựa chọn

Đề bài yêu cầu rõ trong Phần 3: hàm `delete_student_service()` phải gọi `db.delete()` và
`db.commit()` — tức đề bài đã định hướng đi theo **Giải pháp 1 (Hard Delete)**, nên source
code triển khai sẽ theo giải pháp này.

Về mặt phân tích thực tế: **Hard Delete phù hợp với bài toán ở quy mô bài tập** (một trung
tâm đào tạo nhỏ, không có yêu cầu lưu lịch sử/audit), vì đơn giản, đúng chuẩn ORM, và không
phát sinh thêm cột hay logic lọc ở các API khác.

Tuy nhiên, trong thực tế production, nếu học viên có dữ liệu liên quan (điểm danh, bảng điểm,
hóa đơn học phí...), nên cân nhắc **Soft Delete** để: (1) tránh lỗi ràng buộc khóa ngoại,
(2) giữ được lịch sử cho mục đích kiểm toán/báo cáo, (3) cho phép khôi phục nếu xóa nhầm.
Đây là điểm đánh đổi giữa "đơn giản, đúng ngữ nghĩa" và "an toàn, có thể khôi phục" mà nhóm
phát triển cần cân nhắc tùy theo yêu cầu nghiệp vụ thực tế.

---

## Phần 3: Ba bẫy dữ liệu đã xử lý trong code

**Bẫy 1 — Xóa học viên không tồn tại:**
Luôn `find_student_by_id()` trước tiên. Nếu `None`, `raise HTTPException(404, ...)` ngay,
**không đi tiếp** tới bước xóa. Không có chuyện báo "xóa thành công" giả khi không tìm thấy
học viên.

**Bẫy 2 — Xóa trực tiếp object không lấy từ database:**
Một lỗi phổ biến là tự tạo object rồi xóa mà không query trước:
```python
student = StudentModel(id=student_id)   # SAI - object nay la "transient"
db.delete(student)                       # SQLAlchemy khong biet object nay ung voi
                                          # ban ghi nao trong Session/Identity Map
```
Object tạo theo cách này chưa từng được SQLAlchemy Session theo dõi (transient state),
nên `db.delete()` có thể không xóa đúng bản ghi hoặc phát sinh lỗi khó lường. Code đã sửa
luôn lấy `student` từ kết quả `db.query(...).filter(...).first()` — object này ở trạng thái
"persistent", được Session theo dõi đầy đủ, nên `db.delete()` hoạt động chính xác.

**Bẫy 3 — Thiếu `commit()`:**
`db.delete(student)` chỉ đánh dấu bản ghi sẽ bị xóa trong transaction hiện tại của Session.
Nếu không gọi `db.commit()`, thao tác xóa **chưa từng được ghi xuống MySQL** — dữ liệu vẫn
còn nguyên trong bảng `students`. Code đã thêm `db.commit()` ngay sau `db.delete()`.
