# receipt-automation

영수증 이미지를 올리면 OpenAI API로 내용을 추출해 JSON으로 반환하는 FastAPI 서버입니다.

## 추출 항목


| 구분   | 항목                                      |
| ------ | ----------------------------------------- |
| 거래처 | 상호명, 사업자등록번호                    |
| 거래   | 거래일, 품목                              |
| 금액   | 총액, 공급가액, 부가세, 면세 금액, 봉사료 |
| 결제   | 결제수단, 카드 끝 4자리, 승인번호         |
| 회계   | 증빙 종류, 계정과목                       |

영수증에서 읽을 수 없는 값은 `null`로 반환합니다.

## 검증 규칙

* 총액 또는 거래일을 읽지 못하면 확인 대상
* 공급가액 + 부가세 + 면세 금액 + 봉사료가 총액과 다르면 확인 대상
* 3만 원(부가세 포함) 초과인데 적격증빙이 아니면 확인 대상 (세법상 예외 거래는 반영하지 않음)

## 기술 스택

* Python, FastAPI
* OpenAI API (Structured Outputs)
* Pydantic

## 파일 구조

```
main.py           # API 엔드포인트
extractor.py      # OpenAI 호출
schemas.py        # 결과 형식 정의
requirements.txt
```

## 실행 방법

1. 가상환경 생성 및 활성화

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

2. 패키지 설치

```bash
pip install -r requirements.txt
```

3. 프로젝트 폴더에 `.env` 파일 생성

```
OPENAI_API_KEY=발급받은_키
```

4. 서버 실행

```bash
uvicorn main:app --reload
```

5. http://127.0.0.1:8000/docs 에서 테스트

## API


| 메서드 | 경로        | 설명                                                 |
| ------ | ----------- | ---------------------------------------------------- |
| POST   | `/receipts` | 영수증 이미지를 업로드하면 추출 결과를 JSON으로 반환 |

## 예정 작업

* [ ]  추출 정확도 확인
* [ ]  검증 결과를 API 응답에 연결
* [ ]  지출 목적, 사용자, 참석자 입력 받기
* [ ]  중복 영수증, 인식 실패 처리
* [ ]  n8n으로 폴더 감지 및 API 자동 호출
* [ ]  구글 시트 저장, 알림
