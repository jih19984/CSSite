# ====================================
# 필요한 라이브러리 불러오기
# ====================================
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# ====================================
# Django 설정 및 경로 설정
# ====================================
# 프로젝트 루트의 .env 파일을 찾아서 환경 변수로 로드합니다
project_root = Path(__file__).resolve().parent.parent
load_dotenv(project_root / ".env")

# Django 프로젝트의 backend 디렉토리를 Python 경로에 추가
backend_dir = project_root / "backend"
sys.path.insert(0, str(backend_dir))

# Django 설정 모듈 지정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Django 초기화
import django
django.setup()

# ====================================
# GMS OpenAI 클라이언트 import
# ====================================
from config.gms_openai_client import get_gms_openai_client


def get_embedding(text: str) -> list[float]:
    """
    텍스트를 벡터(숫자 배열)로 변환하는 함수

    GMS를 통한 OpenAI API를 사용하여 임베딩을 생성합니다.
    비슷한 의미를 가진 텍스트는 비슷한 숫자 배열로 변환되어,
    나중에 유사한 논문을 찾는 데 사용됩니다.

    Args:
        text (str): 임베딩으로 변환할 텍스트 (논문 요약)

    Returns:
        list[float]: 텍스트를 나타내는 숫자 배열 (1536차원 벡터)
    """
    client = get_gms_openai_client()
    return client.create_embedding(text)
