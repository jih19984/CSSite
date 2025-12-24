"""
임베딩이 누락된 논문을 찾아서 재작업하는 스크립트

이 스크립트는 데이터베이스에서 embedding이 NULL인 논문들을 찾아서
임베딩을 생성하고 업데이트합니다.

사용법:
  docker compose exec backend python scripts/fix_missing_embeddings.py
"""

import os
import sys
import time
from pathlib import Path

# ====================================
# Django 설정 및 경로 설정
# ====================================
# backend/scripts에서 실행되므로 상위 디렉토리가 backend
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

# ====================================
# Django 모델 및 유틸리티 import
# ====================================
from papers.models import Paper
from config.gms_openai_client import get_gms_openai_client


def get_embedding(text: str) -> list[float]:
    """
    텍스트를 임베딩 벡터로 변환

    Args:
        text: 임베딩할 텍스트

    Returns:
        1536차원 임베딩 벡터
    """
    client = get_gms_openai_client()
    return client.create_embedding(text)


def fix_missing_embeddings(batch_size: int = 10, delay: float = 0.5):
    """
    임베딩이 누락된 논문들을 찾아서 임베딩 생성

    Args:
        batch_size: 한 번에 처리할 논문 수 (progress 출력 주기)
        delay: API 호출 간 대기 시간 (초)
    """
    # 1. 임베딩이 없는 논문 찾기
    papers_without_embedding = Paper.objects.filter(embedding__isnull=True)
    total_count = papers_without_embedding.count()

    if total_count == 0:
        print("모든 논문에 임베딩이 있습니다!")
        return

    print(f"임베딩이 누락된 논문: {total_count}개")
    print(f"작업을 시작합니다...\n")

    # 2. 각 논문에 대해 임베딩 생성
    success_count = 0
    error_count = 0

    for idx, paper in enumerate(papers_without_embedding, 1):
        try:
            # 논문 요약(abstract)으로 임베딩 생성
            print(f"[{idx}/{total_count}] Processing: {paper.title[:50]}...")

            embedding = get_embedding(paper.summary)

            # 데이터베이스에 저장
            paper.embedding = embedding
            paper.save(update_fields=['embedding'])

            success_count += 1
            print(f"  ✓ Success (embedding dimension: {len(embedding)})")

            # batch_size마다 진행 상황 출력 및 대기
            if idx % batch_size == 0:
                print(f"\n--- Progress: {idx}/{total_count} ({idx/total_count*100:.1f}%) ---")
                print(f"    Success: {success_count}, Errors: {error_count}\n")
                time.sleep(delay)

        except Exception as e:
            error_count += 1
            print(f"  ✗ Error: {str(e)}")
            continue

    # 3. 최종 결과 출력
    print("\n" + "="*60)
    print("작업 완료!")
    print(f"총 처리: {total_count}개")
    print(f"성공: {success_count}개")
    print(f"실패: {error_count}개")
    print("="*60)


if __name__ == "__main__":
    print("="*60)
    print("임베딩 누락 논문 재작업 스크립트")
    print("="*60 + "\n")

    fix_missing_embeddings(batch_size=10, delay=0.5)
