from typing import Literal, Optional
from pydantic import BaseModel, Field

EvidenceType = Literal[
    "카드전표",
    "현금영수증(지출증빙)",
    "현금영수증(소득공제)",
    "세금계산서",
    "계산서",
    "간이영수증",
    "기타",
]

Category = Literal["복리후생비", "여비교통비", "접대비", "소모품비", "통신비", "기타"]

QUALIFIED = {"카드전표", "현금영수증(지출증빙)", "세금계산서", "계산서"}


def valid_business_number(num: str) -> bool:
    d = [int(c) for c in num if c.isdigit()]
    if len(d) != 10:
        return False
    w = [1, 3, 7, 1, 3, 7, 1, 3, 5]
    s = sum(a * b for a, b in zip(d[:9], w)) + (d[8] * 5) // 10
    return (10 - s % 10) % 10 == d[9]





class Item(BaseModel):
    name: str = Field(description="품목명")
    quantity: Optional[float] = Field(description="수량")
    amount: Optional[int] = Field(description="품목 금액(원, 양수)")


class Receipt(BaseModel):
    """영수증에서 ai가 읽는 학목. 보이지 않는 값은 null 처리"""

    store_name: Optional[str] = Field(description="상호명")
    business_number: Optional[str] = Field(description="공급자 사업자등록번호")
    date: Optional[str] = Field(description="거래일, YYYY-MM-DD")

    subtotal: Optional[int] = Field(description="소계: 할인 전 상품 금액 합계(원)")
    discount_amount: Optional[int] = Field(description="에누리·자체할인 합계(원, 양수)")
    coupon_discount: Optional[int] = Field(description="쿠폰 할인 합계(원, 양수)")
    total_amount: Optional[int] = Field(description="청구액: 실제 결제 금액(원)")

    supply_amount: Optional[int] = Field(description="공급가액 또는 과세물품가액(원)")
    vat: Optional[int] = Field(description="부가세(원)")
    tax_free_amount: Optional[int] = Field(description="면세물품가액(원)")
    service_charge: Optional[int] = Field(description="봉사료(원)")

    payment_method: Optional[str] = Field(description="결제수단")
    card_last4: Optional[str] = Field(description="카드번호 끝 4자리")
    approval_number: Optional[str] = Field(description="승인번호")
    evidence_type: Optional[EvidenceType] = Field(description="증빙 종류")
    category: Category = Field(description="계정과목")
    items: list[Item] = Field(description="상품 목록(할인·쿠폰 줄 제외)")

class ReceiptResult(BaseModel):
    receipt: Receipt
    warnings: list[str]

def check_receipt(data: Receipt) -> list[str]:
    """사람이 확인해야 할 사유를 반환한다."""
    warnings = []
    discount = data.discount_amount or 0
    coupon = data.coupon_discount or 0
    items_sum = sum(i.amount or 0 for i in data.items) if data.items else None

    if data.total_amount is None:
        warnings.append("총액(청구액)을 읽지 못함")
    if data.date is None:
        warnings.append("거래일을 읽지 못함")

    if items_sum is not None and data.subtotal is not None and items_sum != data.subtotal:
        warnings.append("상품 금액 합계가 소계와 다름")

    gross = data.subtotal if data.subtotal is not None else items_sum
    if gross is not None and data.total_amount is not None:
        if gross - discount - coupon != data.total_amount:
            warnings.append("소계에서 할인을 뺀 금액이 총액과 다름")

    if (
        data.total_amount is not None
        and data.supply_amount is not None
        and data.vat is not None
    ):
        parts = (
            data.supply_amount
            + data.vat
            + (data.tax_free_amount or 0)
            + (data.service_charge or 0)
        )
        if parts != data.total_amount + coupon:
            warnings.append("공급가액·부가세·면세 합계가 총액과 다름")

    if data.business_number is None:
        warnings.append("사업자번호를 읽지 못함")
    elif not valid_business_number(data.business_number):
        warnings.append("사업자번호 검증 숫자 오류")

    if (data.total_amount or 0) > 30000 and data.evidence_type not in QUALIFIED:
        warnings.append("3만원 초과인데 적격증빙이 아니거나 확인 불가")

    return warnings