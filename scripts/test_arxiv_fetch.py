"""
arXiv Fetcher 테스트 스크립트
"""
import sys
import os

# Django 설정 추가
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from papers.utils.arxiv_fetcher import fetch_arxiv_full_text

def test_arxiv_fetch():
    """arXiv 전문 가져오기 테스트"""

    # 테스트용 arXiv URL (최신 논문 중 하나)
    test_url = "https://arxiv.org/abs/2512.13654"

    print(f"테스트 URL: {test_url}")
    print("-" * 80)

    try:
        print("PDF 다운로드 및 전문 추출 중...")
        full_text = fetch_arxiv_full_text(test_url)

        if full_text:
            print(f"\n✅ 성공!")
            print(f"추출된 텍스트 길이: {len(full_text):,} 자")
            print(f"\n첫 500자 미리보기:")
            print("-" * 80)
            print(full_text[:500])
            print("-" * 80)
            print(f"\n마지막 500자 미리보기:")
            print("-" * 80)
            print(full_text[-500:])
            print("-" * 80)

            # 일반적인 논문 구조 확인
            sections = ['abstract', 'introduction', 'conclusion', 'references']
            found_sections = []
            for section in sections:
                if section.lower() in full_text.lower():
                    found_sections.append(section)

            print(f"\n발견된 섹션: {', '.join(found_sections)}")
            return True
        else:
            print("❌ 전문을 가져오지 못했습니다.")
            return False

    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_arxiv_fetch()
    sys.exit(0 if success else 1)
