"""
논문 임베딩 상태를 확인하는 스크립트

데이터베이스의 논문들 중 임베딩이 있는 것과 없는 것을 통계로 보여줍니다.

사용법:
  docker compose exec backend python scripts/check_embeddings.py
"""

import os
import sys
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
# Django 모델 import
# ====================================
from papers.models import Paper


def check_embeddings():
    """임베딩 상태 확인"""
    # 전체 논문 수
    total_papers = Paper.objects.count()

    # 임베딩이 있는 논문
    papers_with_embedding = Paper.objects.filter(embedding__isnull=False).count()

    # 임베딩이 없는 논문
    papers_without_embedding = Paper.objects.filter(embedding__isnull=True).count()

    # 결과 출력
    print("="*60)
    print("논문 임베딩 상태 확인")
    print("="*60)
    print(f"\n전체 논문 수: {total_papers}개\n")
    print(f"✓ 임베딩 있음: {papers_with_embedding}개 ({papers_with_embedding/total_papers*100:.1f}%)")
    print(f"✗ 임베딩 없음: {papers_without_embedding}개 ({papers_without_embedding/total_papers*100:.1f}%)")
    print("\n" + "="*60)

    # 임베딩이 없는 논문 일부 출력 (최대 5개)
    if papers_without_embedding > 0:
        print("\n임베딩이 누락된 논문 (최대 5개):")
        print("-"*60)
        missing_papers = Paper.objects.filter(embedding__isnull=True)[:5]
        for idx, paper in enumerate(missing_papers, 1):
            print(f"{idx}. [{paper.id}] {paper.title[:60]}...")
            print(f"   Published: {paper.published_at}")
            print()

        if papers_without_embedding > 5:
            print(f"... 외 {papers_without_embedding - 5}개\n")


if __name__ == "__main__":
    check_embeddings()
