"""Workflow/Activity 간 공유 모델

Workflow/Activity 입출력은 Pydantic BaseModel로 정의하고,
Field(..., description=)으로 필수 필드를 명시한다.
"""

from pydantic import BaseModel, Field


# --- Workflow Input ---
class OrderInput(BaseModel):
    order_id: str = Field(..., description="주문 ID")
    amount: float = Field(..., description="결제 금액")
    currency: str = Field("KRW", description="통화")
    shipping_address: str = Field(..., description="배송지 주소")


# --- Activity Inputs/Outputs ---
class PaymentInput(BaseModel):
    order_id: str = Field(..., description="주문 ID")
    amount: float = Field(..., description="결제 금액")
    currency: str = Field("KRW", description="통화")


class PaymentOutput(BaseModel):
    transaction_id: str = Field(..., description="결제 트랜잭션 ID")
    status: str = Field(..., description="결제 상태")


class ShippingInput(BaseModel):
    order_id: str = Field(..., description="주문 ID")
    transaction_id: str = Field(..., description="결제 트랜잭션 ID")
    address: str = Field(..., description="배송지 주소")


class ShippingOutput(BaseModel):
    tracking_number: str = Field(..., description="배송 추적 번호")
    estimated_delivery: str = Field(..., description="예상 배송일")
