"""
fixtures/embedding/papers_with_embedding.json 파일에서 중복된 논문을 찾는 스크립트

사용법:
  docker compose exec backend python scripts/analyze_fixture_duplicates.py
"""

import json
from pathlib import Path
from collections import Counter

# ====================================
# 파일 경로 설정
# ====================================
FIXTURE_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "embedding" / "papers_with_embedding.json"


def analyze_duplicates():
    """fixtures 파일에서 중복 분석"""

    print("="*60)
    print("Fixtures 중복 분석")
    print("="*60)
    print(f"\n파일 경로: {FIXTURE_PATH}\n")

    if not FIXTURE_PATH.exists():
        print(f"❌ 파일을 찾을 수 없습니다: {FIXTURE_PATH}")
        return

    # JSON 파일 로드
    print("📂 파일 로딩 중...")
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        papers = json.load(f)

    total_count = len(papers)
    print(f"✓ 총 {total_count}개 항목 로드됨\n")

    # 1. 제목별 중복 체크
    print("="*60)
    print("제목별 중복 분석")
    print("="*60)

    title_counter = Counter()
    title_to_indices = {}

    for idx, paper in enumerate(papers):
        title = paper.get("title", f"Unknown_{idx}")
        title_counter[title] += 1

        if title not in title_to_indices:
            title_to_indices[title] = []
        title_to_indices[title].append(idx)

    # 중복된 제목 찾기
    duplicates = {title: count for title, count in title_counter.items() if count > 1}
    unique_titles = len(title_counter)

    print(f"\n고유 제목 수: {unique_titles}개")
    print(f"중복된 제목: {len(duplicates)}개")
    print(f"중복으로 인한 추가 항목: {total_count - unique_titles}개")

    if duplicates:
        print(f"\n상위 중복 항목 (최대 10개):")
        print("-"*60)

        # 중복 횟수가 많은 순으로 정렬
        sorted_duplicates = sorted(duplicates.items(), key=lambda x: x[1], reverse=True)

        for idx, (title, count) in enumerate(sorted_duplicates[:10], 1):
            print(f"{idx}. [{count}회 중복]")
            print(f"   제목: {title[:70]}...")
            print(f"   인덱스: {title_to_indices[title]}")
            print()

        if len(duplicates) > 10:
            print(f"... 외 {len(duplicates) - 10}개\n")

    # 2. paper_id별 중복 체크
    print("\n" + "="*60)
    print("paper_id별 중복 분석")
    print("="*60)

    paper_id_counter = Counter()
    paper_id_to_indices = {}

    for idx, paper in enumerate(papers):
        paper_id = paper.get("paper_id", f"unknown_{idx}")
        paper_id_counter[paper_id] += 1

        if paper_id not in paper_id_to_indices:
            paper_id_to_indices[paper_id] = []
        paper_id_to_indices[paper_id].append(idx)

    # 중복된 paper_id 찾기
    id_duplicates = {pid: count for pid, count in paper_id_counter.items() if count > 1}
    unique_ids = len(paper_id_counter)

    print(f"\n고유 paper_id 수: {unique_ids}개")
    print(f"중복된 paper_id: {len(id_duplicates)}개")

    if id_duplicates:
        print(f"\n상위 중복 항목 (최대 10개):")
        print("-"*60)

        sorted_id_duplicates = sorted(id_duplicates.items(), key=lambda x: x[1], reverse=True)

        for idx, (paper_id, count) in enumerate(sorted_id_duplicates[:10], 1):
            indices = paper_id_to_indices[paper_id]
            print(f"{idx}. [{count}회 중복] paper_id: {paper_id}")
            print(f"   인덱스: {indices}")

            # 첫 번째 항목의 제목 표시
            if indices:
                first_paper = papers[indices[0]]
                print(f"   제목: {first_paper.get('title', 'Unknown')[:70]}...")
            print()

        if len(id_duplicates) > 10:
            print(f"... 외 {len(id_duplicates) - 10}개\n")

    # 3. 요약 및 권장사항
    print("\n" + "="*60)
    print("요약 및 권장사항")
    print("="*60)
    print(f"\n전체 항목 수: {total_count}개")
    print(f"고유 논문 수 (제목 기준): {unique_titles}개")
    print(f"고유 논문 수 (paper_id 기준): {unique_ids}개")
    print(f"중복 제거 시 감소 예상: {total_count - unique_titles}개")

    if duplicates or id_duplicates:
        print("\n⚠ 중복이 발견되었습니다!")
        print("   → 중복을 제거하려면 별도의 스크립트가 필요합니다.")
        print("   → 또는 데이터 수집 시 중복 체크 로직을 추가하세요.")

    # 4. 상세 보고서 저장
    report_path = Path(__file__).resolve().parent.parent / "fixtures" / "embedding" / "duplicates_report.json"
    report = {
        "total_count": total_count,
        "unique_titles": unique_titles,
        "unique_ids": unique_ids,
        "title_duplicates": {
            title: {
                "count": count,
                "indices": title_to_indices[title]
            }
            for title, count in sorted_duplicates
        },
        "paper_id_duplicates": {
            pid: {
                "count": count,
                "indices": paper_id_to_indices[pid]
            }
            for pid, count in sorted_id_duplicates
        } if id_duplicates else {}
    }

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n📄 상세 보고서 저장됨: {report_path}")
    print("\n" + "="*60)


if __name__ == "__main__":
    analyze_duplicates()
