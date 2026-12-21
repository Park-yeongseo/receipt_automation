from fastapi import FastAPI, HTTPException, UploadFile, status

from extractor import extract_receipt
from schemas import ReceiptResult, check_receipt

from settings import settings

app = FastAPI(title="receipt-automation")


@app.post("/receipts", response_model=ReceiptResult)
async def upload_receipt(file: UploadFile):

    if file.content_type not in settings.allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="jpg, png, webp 이미지만 가능합니다",
        )

    data = await file.read()
    if len(data) > settings.max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="파일은 10mb 이하여야 합니다.",
        )

    try:
        receipt = extract_receipt(data, file.content_type)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail=f"AI 추출 실패: {e}"
        )

    if receipt is None:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI가 형식에 맞는 결과를 주지 않았습니다.",
        )

    return ReceiptResult(receipt=receipt, warnings=check_receipt(receipt))
