from enum import Enum
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

# Dữ liệu nội bộ
orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

# Loại bỏ Magic Number: Quản lý trạng thái bằng Enum
class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

class StatusUpdate(BaseModel):
    status: str

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return next((o for o in orders_db if o["id"] == order_id), None)

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    # Sửa lỗi 1: Chặn luồng thực thi và trả mã 404 nếu không tìm thấy đơn hàng
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
        
    # Sửa lỗi 2: Kiểm tra trạng thái hợp lệ dựa trên Enum và trả mã 400 nếu sai
    valid_statuses = [e.value for e in OrderStatus]
    if data.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Trạng thái không hợp lệ"
        )
        
    # Cập nhật dữ liệu khi qua hết các bẫy
    order["status"] = data.status

    return {
        "statusCode": 200, 
        "message": "Cập nhật thành công", 
        "data": order
    }