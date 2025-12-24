"""
데이터베이스와 fixtures 파일을 비교하여 차이점을 찾는 스크립트

사용법:
  docker compose exec backend python scripts/compare_db_and_fixture.py
"""

import os
import sys
import json
from pathlib import Path

# ====================================
# Django 설정 및 경로 설정
# ====================================
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from papers.models import Paper

# ====================================
# 파일 경로 설정
# ====================================
FIXTURE_PATH = backend_dir / "fixtures" / "embedding" / "papers_with_embedding.json"


def compare_db_and_fixture():
    """데이터베이스와 fixtures 비교"""

    print("="*60)
    print("데이터베이스 vs Fixtures 비교")
    print("="*60)

    # 1. 데이터베이스에서 논문 정보 가져오기
    print("\n📊 데이터베이스 조회 중...")
    db_papers = Paper.objects.all()
    db_count = db_papers.count()
    db_with_embedding = Paper.objects.filter(embedding__isnull=False).count()
    db_without_embedding = Paper.objects.filter(embedding__isnull=True).count()

    # 데이터베이스 논문 제목 세트
    db_titles = set(paper.title for paper in db_papers)
    db_papers_dict = {paper.title: paper for paper in db_papers}

    print(f"  전체 논문: {db_count}개")
    print(f"  임베딩 있음: {db_with_embedding}개")
    print(f"  임베딩 없음: {db_without_embedding}개")

    # 2. Fixtures 파일에서 논문 정보 가져오기
    print("\n📂 Fixtures 로딩 중...")
    if not FIXTURE_PATH.exists():
        print(f"❌ Fixtures 파일을 찾을 수 없습니다: {FIXTURE_PATH}")
        return

    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        fixture_papers = json.load(f)

    fixture_count = len(fixture_papers)
    fixture_titles = set(paper.get("title") for paper in fixture_papers if paper.get("title"))

    print(f"  전체 항목: {fixture_count}개")

    # 3. 비교 분석
    print("\n" + "="*60)
    print("비교 분석 결과")
    print("="*60)

    # 3-1. DB에만 있는 논문
    only_in_db = db_titles - fixture_titles
    print(f"\n✓ DB에만 있는 논문: {len(only_in_db)}개")

    if only_in_db:
        print("-"*60)
        for idx, title in enumerate(list(only_in_db)[:5], 1):
            paper = db_papers_dict[title]
            has_embedding = "✓" if paper.embedding is not None else "✗"
            print(f"{idx}. [{has_embedding}] {title[:70]}...")

        if len(only_in_db) > 5:
            print(f"... 외 {len(only_in_db) - 5}개")

    # 3-2. Fixtures에만 있는 논문
    only_in_fixture = fixture_titles - db_titles
    print(f"\n✓ Fixtures에만 있는 논문: {len(only_in_fixture)}개")

    if only_in_fixture:
        print("-"*60)
        for idx, title in enumerate(list(only_in_fixture)[:5], 1):
            print(f"{idx}. {title[:70]}...")

        if len(only_in_fixture) > 5:
            print(f"... 외 {len(only_in_fixture) - 5}개")

    # 3-3. 공통으로 있는 논문
    common_titles = db_titles & fixture_titles
    print(f"\n✓ 공통 논문: {len(common_titles)}개")

    # 3-4. DB에 있지만 임베딩이 없는 논문
    db_missing_embedding = []
    for title in common_titles:
        paper = db_papers_dict[title]
        if paper.embedding is None:
            db_missing_embedding.append(title)

    print(f"\n⚠ DB에 있지만 임베딩이 없는 공통 논문: {len(db_missing_embedding)}개")

    if db_missing_embedding:
        print("-"*60)
        for idx, title in enumerate(db_missing_embedding[:5], 1):
            print(f"{idx}. {title[:70]}...")

        if len(db_missing_embedding) > 5:
            print(f"... 외 {len(db_missing_embedding) - 5}개")

    # 4. 요약 및 권장사항
    print("\n" + "="*60)
    print("요약 및 권장사항")
    print("="*60)
    print(f"\nDB 논문 수: {db_count}개")
    print(f"Fixtures 논문 수: {fixture_count}개")
    print(f"차이: {abs(db_count - fixture_count)}개")

    if only_in_db:
        print(f"\n📌 {len(only_in_db)}개의 논문이 DB에만 있습니다.")
        print("   → 이 논문들을 fixtures에 추가하려면 임베딩을 생성해야 합니다.")

    if only_in_fixture:
        print(f"\n📌 {len(only_in_fixture)}개의 논문이 Fixtures에만 있습니다.")
        print("   → 이 논문들이 DB에 로드되지 않았을 수 있습니다.")

    if db_missing_embedding:
        print(f"\n⚠ {len(db_missing_embedding)}개의 논문이 DB에 있지만 임베딩이 없습니다.")
        print("   → fix_missing_embeddings.py 스크립트를 실행하세요.")

    # 5. 상세 보고서 저장
    report_path = backend_dir / "fixtures" / "embedding" / "db_fixture_comparison.json"
    report = {
        "database": {
            "total": db_count,
            "with_embedding": db_with_embedding,
            "without_embedding": db_without_embedding
        },
        "fixtures": {
            "total": fixture_count
        },
        "comparison": {
            "only_in_db": list(only_in_db),
            "only_in_fixture": list(only_in_fixture),
            "common": len(common_titles),
            "db_missing_embedding": db_missing_embedding
        }
    }

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n📄 상세 보고서 저장됨: {report_path}")
    print("\n" + "="*60)


if __name__ == "__main__":
    compare_db_and_fixture()
