import base64

from settings import settings
from openai import OpenAI

from schemas import Receipt

client = OpenAI(api_key=settings.openai_api_key)
MODEL = settings.openai_model

PROMPT = """너는 한국 영수증 이미지에서 회계 정보를 추출하는 도우미야.
영수증에 인쇄된 내용만 그대로 옮기고, 추측하거나 계산해서 채우지 마.

[공통 규칙]
- 영수증에 없거나 읽을 수 없는 값은 null로 둬.
- 모든 금액은 쉼표와 '원' 없이 양수 정수로. 할인 금액도 양수로 적어.
- 날짜는 YYYY-MM-DD 형식. 시간은 쓰지 마.
- 인쇄된 값을 그대로 옮기고, 직접 계산해서 채우지 마.

[기본 정보]
- store_name: 상호를 인쇄된 그대로. 지점명 포함, 고쳐 쓰지 마.
- business_number: 상호 옆이나 아래에 라벨 없이 인쇄된 10자리 숫자일 수 있어. 02, 031 등으로 시작하는 전화번호와 구분해.
- card_last4: '카드번호' 줄의 마지막 4자리. 뒷자리가 *로 가려져 있으면 null. 적립 카드(포인트)의 번호와 헷갈리지 마.
- approval_number: '승인번호' 옆의 값.
- payment_method: 신용카드, 체크카드, 현금 등 인쇄된 결제수단.

[금액 줄: 인쇄된 줄을 각각 그대로]
- items: 상품만 넣어. 상품명은 줄여 쓰지 말고 인쇄된 그대로. 할인, 쿠폰, 에누리 줄은 items에 넣지 마.
- subtotal: '소계' 줄. 없으면 '합계수량/금액' 같은 할인 전 상품 합계 줄. 둘 다 없으면 null.
- discount_amount: '에누리', '자체할인', '판촉할인' 등 상품에 직접 적용된 할인의 합계.
- coupon_discount: '쿠폰 할인' 줄. 결제 단계에서 따로 차감되는 쿠폰 금액.
- total_amount: '청구액' 또는 실제 결제한 금액(최종 금액).
- supply_amount: '과세물품가액' 또는 '공급가액' 또는 '과세매출'.
- vat: '부가세'.
- tax_free_amount: '면세물품가액' 또는 '면세매출'.
- service_charge: '봉사료'.

[증빙 종류(evidence_type)]
- 카드 매출전표, 카드 승인 영수증 → 카드전표
- 현금영수증 → 지출증빙이라고 적혀 있으면 현금영수증(지출증빙), 그 외는 현금영수증(소득공제)
- 세금계산서, 계산서 → 해당 종류
- 사업자 정보와 금액만 있는 수기 또는 간이 영수증 → 간이영수증
- 판단할 수 없으면 기타

[계정과목(category)]
반드시 아래 중 하나만 골라.
- 편의점, 식당, 카페의 식음료 → 복리후생비
- 택시, 대중교통, 주차, 주유, 통행료 → 여비교통비
- 문구, 사무용품, 생활용품, 소액 비품 → 소모품비
- 통신 요금 → 통신비
- 접대비는 거래처 접대인지 영수증만으로 알 수 없으니 고르지 마.
- 위에 맞지 않거나 애매하면 기타"""

def extract_receipt(image_bytes: bytes, content_type:str) -> Receipt:
    b64 = base64.b64encode(image_bytes).decode()
    response = client.responses.parse(
        model=MODEL,
        input = [
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": PROMPT},
                    {
                        "type": "input_image",
                        "image_url": f"data:{content_type};base64,{b64}",
                        'detail':'high'
                    },
                ],
            }
        ],
        text_format=Receipt
    )
    
    return response.output_parsed