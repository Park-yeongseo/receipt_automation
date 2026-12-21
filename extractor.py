import base64

from settings import settings
from openai import OpenAI

from schemas import Receipt

client = OpenAI(api_key=settings.openai_api_key)
MODEL = settings.openai_model

PROMPT = """한국 영수증 이미지에서 항목을 추출해.
- 영수증에 보이지 않는 값은 추측하지 말고 null로 둬.
- 금액은 쉼표와 '원' 없이 정수로.
- 날짜는 YYYY-MM-DD.
- 계정과목(category)은 주어진 목록 중에서만 골라."""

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