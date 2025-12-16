# ====================================
# 필요한 라이브러리 불러오기
# ====================================
import arxiv  # arXiv API를 사용하기 위한 라이브러리 (학술 논문 검색 및 다운로드)
import json   # JSON 파일을 읽고 쓰기 위한 라이브러리
import time   # 시간 측정을 위한 라이브러리 (프로그램 실행 시간 계산용)

# ====================================
# 상수 정의: 수집할 컴퓨터 과학 카테고리 목록
# ====================================
# arXiv에서 제공하는 다양한 컴퓨터 과학 분야의 카테고리를 정의합니다.
# 딕셔너리 형태로 "카테고리 코드": "카테고리 설명" 쌍으로 저장됩니다.
CATEGORIES = {
    "cs.IR": "Information Retrieval",                      # 정보 검색
    "cs.DS": "Data Structures and Algorithms",             # 자료구조 및 알고리즘
    "cs.AI": "Artificial Intelligence",                    # 인공지능
    "cs.CV": "Computer Vision",                            # 컴퓨터 비전
    "cs.LG": "Machine Learning",                           # 머신러닝
    "cs.CL": "Computation and Language",                   # 자연어 처리
    "cs.HC": "Human-Computer Interaction",                 # 인간-컴퓨터 상호작용
    "cs.DB": "Databases",                                  # 데이터베이스
    "cs.NE": "Neural and Evolutionary Computing",          # 신경망 및 진화 컴퓨팅
    "cs.DC": "Distributed, Parallel, and Cluster Computing" # 분산/병렬/클러스터 컴퓨팅
}

def collect_papers_for_erd(total_limit=5000, output_file="papers_dataset.json"):
    """
    arXiv에서 논문 데이터를 수집하여 JSON 파일로 저장하는 함수
    
    이 함수는 지정된 컴퓨터 과학 카테고리들로부터 논문들을 수집합니다.
    수집된 논문 정보는 데이터베이스에 저장하기 적합한 형태로 가공됩니다.
    
    매개변수 (Parameters):
        total_limit (int): 수집할 총 논문 개수 (기본값: 5000)
        output_file (str): 결과를 저장할 JSON 파일 이름 (기본값: "papers_dataset.json")
    
    반환값: 없음 (결과는 파일로 저장됨)
    """
    # ====================================
    # 1단계: arXiv API 클라이언트 설정
    # ====================================
    # arXiv API 서버와 통신하기 위한 클라이언트를 생성합니다.
    # 서버에 과부하를 주지 않기 위해 몇 가지 제한을 설정합니다.
    client = arxiv.Client(
        page_size=100,        # 한 번에 가져올 논문 개수 (100개씩 가져옴)
        delay_seconds=3.0,    # 각 요청 사이의 대기 시간 (3초) - 서버 보호를 위함
        num_retries=3         # 요청 실패 시 재시도 횟수 (최대 3번)
    )
    
    # ====================================
    # 2단계: 카테고리별 수집 개수 계산
    # ====================================
    # 전체 목표 개수를 카테고리 개수로 나누어 각 카테고리당 수집할 논문 수를 계산합니다.
    # 예: total_limit=5000이고 카테고리가 10개면, 카테고리당 500개씩 수집
    papers_per_category = total_limit // len(CATEGORIES)  # // 는 정수 나눗셈 (소수점 버림)
    
    # 모든 논문 데이터를 담을 빈 리스트를 생성합니다.
    all_papers = []
    
    # 사용자에게 작업 시작을 알립니다.
    print(f"Starting collection of approximately {total_limit} papers ({papers_per_category} per category)...")
    
    # 전체 작업의 시작 시간을 기록합니다 (나중에 소요 시간을 계산하기 위함)
    start_time = time.time()
    
    # ====================================
    # 3단계: 각 카테고리별로 논문 수집
    # ====================================
    # CATEGORIES 딕셔너리의 각 항목에 대해 반복합니다.
    # cat_code: 카테고리 코드 (예: "cs.AI")
    # cat_name: 카테고리 이름 (예: "Artificial Intelligence")
    for cat_code, cat_name in CATEGORIES.items():
        # 현재 처리 중인 카테고리를 사용자에게 알립니다.
        print(f"\nFetching category: {cat_code} ({cat_name})...")
        
        # ====================================
        # 3-1단계: 검색 쿼리 생성
        # ====================================
        # arXiv API에 보낼 검색 쿼리를 생성합니다.
        search = arxiv.Search(
            query=f"cat:{cat_code}",                         # 검색 조건: 특정 카테고리의 논문
            max_results=papers_per_category,                  # 최대 결과 개수
            sort_by=arxiv.SortCriterion.SubmittedDate        # 정렬 기준: 제출일 기준
        )
        
        # 현재 카테고리에서 수집한 논문 개수를 세기 위한 변수
        count = 0
        
        # ====================================
        # 3-2단계: 논문 데이터 수집 및 가공
        # ====================================
        try:
            # client.results()는 검색 결과를 하나씩 반환합니다.
            # 페이지네이션(pagination)은 자동으로 처리됩니다.
            for paper in client.results(search):
                # ====================================
                # 각 논문의 정보를 딕셔너리 형태로 구조화합니다.
                # ====================================
                paper_data = {
                    # 논문 제목
                    "title": paper.title,
                    
                    # 저자 목록을 쉼표로 구분된 하나의 문자열로 변환
                    # [a.name for a in paper.authors] - 모든 저자의 이름을 리스트로 만듦
                    # ", ".join(...) - 리스트의 항목들을 ", "로 연결하여 하나의 문자열로 만듦
                    "authors": ", ".join([a.name for a in paper.authors]),
                    
                    # 논문 요약 (줄바꿈 문자를 공백으로 변환하여 한 줄로 만듦)
                    "summary": paper.summary.replace("\n", " "),
                    
                    # 논문 PDF 다운로드 URL
                    "url": paper.pdf_url,
                    
                    # 논문 게시 날짜 (문자열로 변환)
                    "published_at": str(paper.published),
                    
                    # 임베딩 벡터 (나중에 생성할 예정이므로 현재는 None)
                    "embedding": None,
                    
                    # ====================================
                    # 메타데이터: 나중에 Category 테이블과 연결하기 위한 정보
                    # ====================================
                    "category_code": cat_code,   # 카테고리 코드
                    "category_name": cat_name    # 카테고리 이름
                }
                
                # 가공한 논문 데이터를 전체 리스트에 추가
                all_papers.append(paper_data)
                
                # 수집한 논문 개수 증가
                count += 1
                
                # 100개마다 진행 상황을 출력 (사용자에게 진행 상황을 알려줌)
                if count % 100 == 0:  # %는 나머지 연산자 (100으로 나눈 나머지가 0이면 100의 배수)
                    print(f"  - Collected {count} papers so far for {cat_code}...")
            
            # 현재 카테고리의 수집 완료를 알림
            print(f"  > Finished {cat_code}: {count} papers collected.")
            
        except Exception as e:
            # 오류가 발생한 경우 오류 메시지를 출력하고 다음 카테고리로 진행
            # Exception은 모든 종류의 오류를 포괄하는 타입
            # e는 발생한 오류 객체 (오류에 대한 상세 정보 포함)
            print(f"  ! Error fetching {cat_code}: {e}")
            
    # ====================================
    # 4단계: 수집한 데이터를 JSON 파일로 저장
    # ====================================
    # 'with' 문을 사용하면 파일을 자동으로 열고 닫아줍니다.
    with open(output_file, "w", encoding="utf-8") as f:
        # json.dump()로 파이썬 데이터를 JSON 파일로 저장
        json.dump(
            all_papers,          # 저장할 데이터
            f,                   # 저장할 파일 객체
            ensure_ascii=False,  # 한글 등 비ASCII 문자를 그대로 저장
            indent=4             # 들여쓰기 4칸으로 보기 좋게 포맷팅
        )
        
    # ====================================
    # 5단계: 작업 완료 정보 출력
    # ====================================
    # 총 소요 시간 계산 (현재 시간 - 시작 시간)
    elapsed_time = time.time() - start_time
    
    # 완료 메시지 출력
    print(f"\nDone! Saved {len(all_papers)} papers to {output_file}")
    print(f"Total time elapsed: {elapsed_time:.2f} seconds")  # .2f는 소수점 둘째 자리까지 표시

def save_categories_meta(output_file="categories.json"):
    """
    카테고리 정보를 별도의 JSON 파일로 저장하는 함수
    
    이 함수는 CATEGORIES 딕셔너리에 정의된 카테고리 정보를
    데이터베이스의 Category 테이블에 저장하기 적합한 형태로 변환하여 저장합니다.
    
    매개변수 (Parameters):
        output_file (str): 카테고리 정보를 저장할 JSON 파일 이름 (기본값: "categories.json")
    
    반환값: 없음 (결과는 파일로 저장됨)
    """
    # ====================================
    # 1단계: 카테고리 데이터를 리스트 형태로 변환
    # ====================================
    # 리스트 컴프리헨션(list comprehension)을 사용하여
    # CATEGORIES 딕셔너리를 리스트 형태로 변환합니다.
    # 각 항목은 {"code": "코드", "name": "이름"} 형태의 딕셔너리가 됩니다.
    categories_data = [
        {"code": code, "name": name}  # 딕셔너리 생성
        for code, name in CATEGORIES.items()  # CATEGORIES의 각 항목에 대해 반복
    ]
    
    # ====================================
    # 2단계: JSON 파일로 저장
    # ====================================
    # 'with' 문으로 파일을 열고 (작업 완료 시 자동으로 닫힘)
    with open(output_file, "w", encoding="utf-8") as f:
        # JSON 형식으로 파일에 저장
        json.dump(
            categories_data,     # 저장할 데이터
            f,                   # 저장할 파일 객체
            ensure_ascii=False,  # 한글 등 비ASCII 문자를 그대로 저장
            indent=4             # 들여쓰기로 보기 좋게 포맷팅
        )
    
    # 저장 완료 메시지 출력
    print(f"Saved category metadata to {output_file}")

# ====================================
# 프로그램의 시작점 (메인 실행 블록)
# ====================================
# 이 블록은 이 파일이 직접 실행될 때만 실행됩니다.
# 다른 파일에서 import하여 사용할 때는 실행되지 않습니다.
if __name__ == "__main__":
    # ====================================
    # 1단계: 카테고리 메타데이터 저장
    # ====================================
    # 먼저 카테고리 정보를 별도의 JSON 파일로 저장합니다.
    # 이 파일은 나중에 데이터베이스의 Category 테이블을 초기화하는 데 사용됩니다.
    save_categories_meta()
    
    # ====================================
    # 2단계: 논문 데이터 수집
    # ====================================
    # arXiv에서 논문 데이터를 수집합니다.
    # total_limit=5000 : 총 5000개의 논문을 수집합니다.
    # 
    # 주의: 처음 테스트할 때는 작은 숫자(예: 100)로 시작하는 것을 권장합니다.
    # 5000개를 수집하는 데는 상당한 시간이 걸립니다 (약 1-2시간).
    # 
    # 테스트용 예시:
    # collect_papers_for_erd(total_limit=100)  # 100개만 수집
    collect_papers_for_erd(total_limit=5000)
