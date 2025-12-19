# ====================================
# 필요한 라이브러리 불러오기
# ====================================
import os         # 운영체제와 상호작용하기 위한 라이브러리 (환경변수 읽기용)
import requests   # HTTP 요청을 보내기 위한 라이브러리 (API 호출용)
from dotenv import load_dotenv  # .env 파일에서 환경 변수를 로드하기 위한 라이브러리

# ====================================
# .env 파일 로드
# ====================================
# 프로젝트 루트의 .env 파일을 찾아서 환경 변수로 로드합니다
load_dotenv()

# ====================================
# 환경 변수에서 API 키 가져오기
# ====================================
# GMS_KEY: SSAFY에서 제공하는 OpenAI API 접근을 위한 인증 키
# os.getenv()는 시스템 환경 변수에서 값을 읽어옵니다.
# 환경 변수가 설정되지 않았으면 None이 반환됩니다.
GMS_KEY = os.getenv("GMS_KEY")

# ====================================
# 상수 정의: API URL
# ====================================
# SSAFY GMS를 통한 OpenAI API 엔드포인트 URL
# 일반적인 OpenAI URL 앞에 SSAFY의 게이트웨이 주소가 추가된 형태입니다
URL = "https://gms.ssafy.io/gmsapi/api.openai.com/v1/embeddings"


def get_embedding(text: str) -> list[float]:
    """
    텍스트를 벡터(숫자 배열)로 변환하는 함수
    
    임베딩(Embedding)이란 텍스트를 컴퓨터가 이해할 수 있는 숫자 배열로 변환하는 것입니다.
    비슷한 의미를 가진 텍스트는 비슷한 숫자 배열로 변환되어,
    나중에 유사한 논문을 찾는 데 사용됩니다.
    
    Args:
        text (str): 임베딩으로 변환할 텍스트 (논문 요약)
    
    Returns:
        list[float]: 텍스트를 나타내는 숫자 배열 (벡터)
    """
    # ====================================
    # 1단계: API 요청에 필요한 데이터 준비 (payload)
    # ====================================
    payload = {
        # 사용할 OpenAI 임베딩 모델 이름
        # "text-embedding-3-small"은 빠르고 효율적인 소형 모델입니다
        "model": "text-embedding-3-small",
        
        # 임베딩으로 변환할 텍스트
        # text.strip(): 텍스트 앞뒤의 공백 제거
        # [:2000]: 처음 2000자까지만 사용 (API 제한 및 비용 절감을 위함)
        "input": text.strip()[:2000]
    }

    # ====================================
    # 2단계: HTTP 요청 헤더 설정
    # ====================================
    headers = {
        # 요청 본문이 JSON 형식임을 서버에 알림
        "Content-Type": "application/json",
        
        # API 인증을 위한 토큰 (Bearer 토큰 방식)
        # f"Bearer {GMS_KEY}" - f-string으로 GMS_KEY 값을 문자열에 삽입
        "Authorization": f"Bearer {GMS_KEY}"
    }

    # ====================================
    # 3단계: API 서버에 POST 요청 보내기
    # ====================================
    # requests.post(): HTTP POST 요청을 보냅니다
    # - URL: 요청을 보낼 서버 주소
    # - json=payload: payload를 JSON 형식으로 변환하여 요청 본문에 포함
    # - headers=headers: 위에서 설정한 헤더 정보 포함
    response = requests.post(URL, json=payload, headers=headers)
    
    # ====================================
    # 4단계: 응답 상태 확인
    # ====================================
    # raise_for_status(): HTTP 오류가 있으면 예외를 발생시킵니다
    # 예: 404 Not Found, 500 Server Error 등
    response.raise_for_status()

    # ====================================
    # 5단계: 응답에서 임베딩 벡터 추출하여 반환
    # ====================================
    # response.json(): JSON 형식의 응답을 파이썬 딕셔너리로 변환
    # ["data"]: 응답의 "data" 필드 접근
    # [0]: 첫 번째 결과 항목 선택 (리스트의 첫 번째 요소)
    # ["embedding"]: 임베딩 벡터 추출
    return response.json()["data"][0]["embedding"]
