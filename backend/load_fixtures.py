#!/usr/bin/env python
"""
Fixtures 데이터를 DB에 로드하는 스크립트
Usage: docker-compose exec backend python load_fixtures.py
"""
import os
import sys
import json
import django
from datetime import datetime
from django.utils import timezone

# Django 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from papers.models import Category, Paper


def load_embeddings_map():
    """임베딩 데이터 로드하여 제목 기반 맵 생성"""
    file_path = '/fixtures/embedding/papers_with_embedding.json'
    print(f"\n🔌 임베딩 데이터 로드 중... ({file_path})")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            embedded_papers = json.load(f)
            
        embedding_map = {}
        for p in embedded_papers:
            if 'title' in p and 'embedding' in p:
                embedding_map[p['title']] = p['embedding']
                
        print(f"   - 임베딩 데이터 {len(embedding_map)}개 로드 완료")
        return embedding_map
    except FileNotFoundError:
        print(f"   ⚠️  임베딩 파일을 찾을 수 없습니다. (임베딩 없이 진행)")
        return {}
    except Exception as e:
        print(f"   ⚠️  임베딩 로드 중 에러: {str(e)}")
        return {}


def load_categories():
    """카테고리 데이터 로드"""
    print("\n📁 카테고리 로드 중...")
    
    file_path = './fixtures/cleaned/categories.json'
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            categories = json.load(f)
        
        created_count = 0
        existing_count = 0
        
        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                code=cat_data['code'],
                defaults={'name': cat_data['name']}
            )
            
            if created:
                print(f"  ✅ Created: {category.code} - {category.name}")
                created_count += 1
            else:
                print(f"  ⏭️  Already exists: {category.code} - {category.name}")
                existing_count += 1
        
        print(f"\n✅ 카테고리 로드 완료!")
        print(f"   - 새로 생성: {created_count}개")
        print(f"   - 기존 존재: {existing_count}개")
        print(f"   - 전체: {Category.objects.count()}개")
        
        return True
    
    except FileNotFoundError:
        print(f"❌ 파일을 찾을 수 없습니다: {file_path}")
        return False
    except Exception as e:
        print(f"❌ 에러 발생: {str(e)}")
        return False


def load_papers(limit=None, with_embedding=False):
    """논문 데이터 로드"""
    print("\n📁 논문 데이터 로드 중...")

    # embedding 포함 여부에 따라 다른 파일 사용
    if with_embedding:
        file_path = './fixtures/embedding/papers_with_embedding.json'
        print("   (embedding 데이터 포함)")
    else:
        file_path = './fixtures/cleaned/papers_dataset.json'
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            papers_data = json.load(f)
        
        total = len(papers_data)
        if limit:
            papers_data = papers_data[:limit]
            print(f"   (전체 {total}개 중 {limit}개만 로드)")
        
        created_count = 0
        updated_count = 0
        skipped_count = 0
        error_count = 0
        
        for idx, paper_data in enumerate(papers_data, 1):
            try:
                # embedding 데이터의 경우 category_code가 없을 수 있음
                if with_embedding:
                    # embedding 파일에는 category_code가 없으므로 기본 카테고리 사용하거나 스킵
                    # 또는 title로 기존 논문 찾아서 embedding만 업데이트
                    try:
                        # title로 기존 논문 찾기
                        paper = Paper.objects.get(title=paper_data['title'][:500])
                        # embedding 업데이트
                        if paper_data.get('embedding'):
                            paper.embedding = paper_data['embedding']
                            paper.save()
                            created_count += 1
                            if idx % 100 == 0:
                                print(f"  📝 Progress: {idx}/{len(papers_data)} ({created_count} updated)")
                        continue
                    except Paper.DoesNotExist:
                        # 새 논문인 경우 기본 카테고리 사용 (나중에 수동 업데이트 필요)
                        print(f"  ⚠️  Paper not found, skipping: {paper_data['title'][:50]}...")
                        skipped_count += 1
                        continue

                # Category 확인
                try:
                    category = Category.objects.get(code=paper_data['category_code'])
                except Category.DoesNotExist:
                    print(f"  ⚠️  Category not found: {paper_data['category_code']} (skipping)")
                    skipped_count += 1
                    continue

                # published_at 파싱
                published_at = None
                if paper_data.get('published_at'):
                    try:
                        published_at = datetime.fromisoformat(paper_data['published_at'].replace('+00:00', '+0000'))
                        published_at = timezone.make_aware(published_at) if timezone.is_naive(published_at) else published_at
                    except Exception:
                        pass

                # Paper 생성 (URL을 unique key로 사용)
                paper, created = Paper.objects.get_or_create(
                    url=paper_data['url'],
                    defaults={
                        'title': paper_data['title'][:500],
                        'authors': paper_data['authors'],
                        'summary': paper_data['summary'],
                        'published_at': published_at or timezone.now(),
                        'category': category,
                        'embedding': paper_data.get('embedding')
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    # 이미 존재하는 경우, 임베딩이 비어있으면 업데이트
                    if paper.embedding is None and embedding is not None:
                        paper.embedding = embedding
                        paper.save()
                        updated_count += 1

                if idx % 100 == 0:
                    print(f"  📝 Progress: {idx}/{len(papers_data)} ({created_count} created, {updated_count} updated)")

            except Exception as e:
                error_count += 1
                if error_count <= 5:  # 처음 5개 에러만 출력
                    print(f"  ❌ Error at {idx}: {str(e)[:100]}")
                continue
        
        print(f"\n✅ 논문 데이터 로드 완료!")
        print(f"   - 새로 생성: {created_count}개")
        print(f"   - 업데이트(임베딩): {updated_count}개")
        print(f"   - 건너뜀: {skipped_count}개")
        print(f"   - 에러: {error_count}개")
        print(f"   - 전체: {Paper.objects.count()}개")
        
        return True
    
    except FileNotFoundError:
        print(f"❌ 파일을 찾을 수 없습니다: {file_path}")
        return False
    except Exception as e:
        print(f"❌ 에러 발생: {str(e)}")
        return False


def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("📦 Fixtures 데이터 로드 시작")
    print("=" * 60)

    # 환경 변수로 옵션 설정
    limit = int(os.getenv('PAPER_LIMIT', 0)) or None
    with_embedding = os.getenv('WITH_EMBEDDING', '').lower() in ('true', '1', 'yes')

    # 1. 카테고리 로드 (embedding만 로드하는 경우 스킵)
    if not with_embedding:
        if not load_categories():
            print("\n❌ 카테고리 로드 실패. 종료합니다.")
            sys.exit(1)

    # 2. 논문 데이터 로드
    if not load_papers(limit=limit, with_embedding=with_embedding):
        print("\n❌ 논문 데이터 로드 실패.")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ 모든 데이터 로드 완료!")
    print("=" * 60)
    print(f"\n📊 최종 통계:")
    print(f"   - Categories: {Category.objects.count()}개")
    print(f"   - Papers: {Paper.objects.count()}개")
    print()


if __name__ == '__main__':
    main()
