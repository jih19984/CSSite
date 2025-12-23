from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from .models import Paper, PaperReview, Bookmark, Category

User = get_user_model()

class PaperReviewTestCase(TestCase):
    def setUp(self):
        # 테스트 데이터 설정
        self.client = APIClient()
        self.user = User.objects.create_user(email='test@example.com', password='password123')
        self.client.force_authenticate(user=self.user)
        
        self.category = Category.objects.create(code='cs.AI', name='Artificial Intelligence')
        self.paper = Paper.objects.create(
            title='Test Paper',
            summary='This is a test summary.',
            category=self.category,
            url='http://arxiv.org/abs/1234.5678'
        )

    def test_create_review(self):
        """리뷰 작성 테스트"""
        data = {
            'rating': 5,
            'content': 'Excellent paper!'
        }
        response = self.client.post(f'/api/papers/{self.paper.id}/reviews/create/', data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PaperReview.objects.count(), 1)
        self.assertEqual(PaperReview.objects.get().content, 'Excellent paper!')

    def test_create_duplicate_review(self):
        """중복 리뷰 작성 방지 테스트"""
        PaperReview.objects.create(user=self.user, paper=self.paper, rating=3, content='First review')
        
        data = {
            'rating': 4,
            'content': 'Second review'
        }
        response = self.client.post(f'/api/papers/{self.paper.id}/reviews/create/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_reviews(self):
        """리뷰 목록 조회 테스트"""
        PaperReview.objects.create(user=self.user, paper=self.paper, rating=4, content='Good')
        
        response = self.client.get(f'/api/papers/{self.paper.id}/reviews/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class BookmarkTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(email='bookmark@example.com', password='password123')
        self.client.force_authenticate(user=self.user)
        
        self.category = Category.objects.create(code='cs.CV', name='Computer Vision')
        self.paper = Paper.objects.create(title='Vision Paper', category=self.category)

    def test_toggle_bookmark(self):
        """북마크 토글(생성 및 삭제) 테스트"""
        # 1. 북마크 생성
        response = self.client.post(f'/api/papers/{self.paper.id}/bookmark/')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['bookmarked'])
        self.assertTrue(Bookmark.objects.filter(user=self.user, paper=self.paper).exists())

        # 2. 북마크 해제 (같은 요청 다시 전송)
        response = self.client.post(f'/api/papers/{self.paper.id}/bookmark/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['bookmarked'])
        self.assertFalse(Bookmark.objects.filter(user=self.user, paper=self.paper).exists())

    def test_list_bookmarks(self):
        """북마크 목록 조회 테스트"""
        Bookmark.objects.create(user=self.user, paper=self.paper)
        
        response = self.client.get('/api/papers/bookmarks/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], self.paper.id)
