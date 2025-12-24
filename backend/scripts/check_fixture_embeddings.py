"""
fixtures/embedding/papers_with_embedding.json 파일에서 임베딩이 누락된 항목을 찾는 스크립트

사용법:
  docker compose exec backend python scripts/check_fixture_embeddings.py
"""

import json
from pathlib import Path

# ====================================
# 파일 경로 설정
# ====================================
FIXTURE_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "embedding" / "papers_with_embedding.json"


def check_fixture_embeddings():
    """fixtures 파일에서 임베딩 상태 확인"""

    print("="*60)
    print("Fixtures 임베딩 상태 확인")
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

    # 임베딩 상태 확인
    papers_with_embedding = []
    papers_without_embedding = []
    invalid_embedding = []

    for idx, paper in enumerate(papers):
        paper_id = paper.get("paper_id", f"index_{idx}")
        title = paper.get("title", "Unknown")
        embedding = paper.get("embedding")

        if embedding is None:
            papers_without_embedding.append({
                "index": idx,
                "paper_id": paper_id,
                "title": title,
                "reason": "embedding is None"
            })
        elif not isinstance(embedding, list):
            invalid_embedding.append({
                "index": idx,
                "paper_id": paper_id,
                "title": title,
                "reason": f"embedding is not a list (type: {type(embedding).__name__})"
            })
        elif len(embedding) == 0:
            invalid_embedding.append({
                "index": idx,
                "paper_id": paper_id,
                "title": title,
                "reason": "embedding is empty list"
            })
        elif len(embedding) != 1536:
            invalid_embedding.append({
                "index": idx,
                "paper_id": paper_id,
                "title": title,
                "reason": f"embedding dimension is {len(embedding)} (expected 1536)"
            })
        else:
            papers_with_embedding.append(paper_id)

    # 결과 출력
    print("="*60)
    print("분석 결과")
    print("="*60)
    print(f"\n전체 항목: {total_count}개\n")
    print(f"✓ 정상 임베딩: {len(papers_with_embedding)}개 ({len(papers_with_embedding)/total_count*100:.1f}%)")
    print(f"✗ 임베딩 없음: {len(papers_without_embedding)}개 ({len(papers_without_embedding)/total_count*100:.1f}%)")
    print(f"⚠ 비정상 임베딩: {len(invalid_embedding)}개 ({len(invalid_embedding)/total_count*100:.1f}%)")
    print("\n" + "="*60)

    # 임베딩이 없는 항목 출력
    if papers_without_embedding:
        print(f"\n❌ 임베딩이 누락된 항목 ({len(papers_without_embedding)}개):")
        print("-"*60)
        for item in papers_without_embedding[:10]:
            print(f"Index {item['index']}: [{item['paper_id']}]")
            print(f"  Title: {item['title'][:70]}...")
            print(f"  Reason: {item['reason']}")
            print()

        if len(papers_without_embedding) > 10:
            print(f"... 외 {len(papers_without_embedding) - 10}개\n")

    # 비정상 임베딩 출력
    if invalid_embedding:
        print(f"\n⚠ 비정상 임베딩 항목 ({len(invalid_embedding)}개):")
        print("-"*60)
        for item in invalid_embedding[:10]:
            print(f"Index {item['index']}: [{item['paper_id']}]")
            print(f"  Title: {item['title'][:70]}...")
            print(f"  Reason: {item['reason']}")
            print()

        if len(invalid_embedding) > 10:
            print(f"... 외 {len(invalid_embedding) - 10}개\n")

    # 문제가 있는 항목들의 인덱스 파일로 저장
    if papers_without_embedding or invalid_embedding:
        output_path = Path(__file__).resolve().parent.parent / "fixtures" / "embedding" / "missing_embeddings_report.json"
        report = {
            "total_count": total_count,
            "valid_count": len(papers_with_embedding),
            "missing_count": len(papers_without_embedding),
            "invalid_count": len(invalid_embedding),
            "missing_items": papers_without_embedding,
            "invalid_items": invalid_embedding
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"\n📄 상세 보고서 저장됨: {output_path}")


if __name__ == "__main__":
    check_fixture_embeddings()
