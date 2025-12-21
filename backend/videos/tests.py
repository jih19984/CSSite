from django.test import TestCase
from .utils import extract_youtube_id


class YoutubeExtractorTestCase(TestCase):
    """YouTube ID 추출 테스트"""

    def test_extract_from_watch_url(self):
        """watch URL에서 ID 추출"""
        url = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
        self.assertEqual(extract_youtube_id(url), 'dQw4w9WgXcQ')

    def test_extract_from_short_url(self):
        """youtu.be 단축 URL에서 ID 추출"""
        url = 'https://youtu.be/dQw4w9WgXcQ'
        self.assertEqual(extract_youtube_id(url), 'dQw4w9WgXcQ')

    def test_extract_from_embed_url(self):
        """embed URL에서 ID 추출"""
        url = 'https://www.youtube.com/embed/dQw4w9WgXcQ'
        self.assertEqual(extract_youtube_id(url), 'dQw4w9WgXcQ')

    def test_invalid_url(self):
        """유효하지 않은 URL"""
        url = 'https://www.google.com'
        self.assertIsNone(extract_youtube_id(url))

    def test_empty_url(self):
        """빈 URL"""
        self.assertIsNone(extract_youtube_id(''))
        self.assertIsNone(extract_youtube_id(None))
