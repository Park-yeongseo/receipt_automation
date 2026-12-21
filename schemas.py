from platform import node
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


class ReceiptResult(BaseModel):
    receipt: Receipt
    warnings: list[str]


class Item(BaseModel):
    name: str = Field(description="품목명")
    quantity: Optional[float] = Field(description="수량")
    amount: Optional[int] = Field(description="품목 금액(원)")


class Receipt(BaseModel):
    """영수증에서 ai가 읽는 학목. 보이지 않는 값은 null 처리"""

    store_mane: Optional[str] = Field(description="상호명")
    business_number: Optional[str] = Field(description="공급자 사업자 등록번호")
    date: Optional[str] = Field(description="거래일, YYYY-MM-DD")
    total_amount: Optional[int] = Field(description="총액(원")
    supply_amount: Optional[int] = Field(description="공급가액(원)")
    vat: Optional[int] = Field(description="부가세(원)")
    tax_free_amount: Optional[int] = Field(description="면세 금액(원)")
    service_charge: Optional[int] = Field(description="봉사료(원)")
    payment_method: Optional[str] = Field(description="결제 수단")
    card_last4: Optional[str] = Field(description="카드 번호 끝 4자리")
    approval_number: Optional[str] = Field(description="승인번호")
    evidence_type: Optional[EvidenceType] = Field(description="증빙 종류")
    category: Optional[Category] = Field(description="계정과목")
    items: list[Item] = Field(description="품목 목록")


def check_receipt(data: Receipt) -> list[str]:
    """사람이 확인해야 할 사유를 반환한다."""
    warnings = []

    if data.total_amount is None:
        warnings.append("총액을 읽지 못함")

    elif data.supply_amount is not None and data.vat is not None:
        parts = (
            data.supply_amount
            + data.vat
            + (data.tax_free_amount or 0)
            + (data.service_charge or 0)
        )

        if parts != data.total_amount:
            warnings.append("금액 구성의 합이 총액과 다름")

    if data.date is None:
        warnings.append("거래일을 읽지 못함")

    if (data.total_amount or 0) > 30000 and data.evidence_type not in QUALIFIED:
        warnings.append("3만원 초과인데 적격증빙이 아니거나 확인 불가")

    return warnings
