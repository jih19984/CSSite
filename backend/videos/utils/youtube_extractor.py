"""
YouTube URL에서 비디오 ID를 추출하는 유틸리티
"""
import re
from urllib.parse import urlparse, parse_qs


def extract_youtube_id(url):
    """
    다양한 형식의 YouTube URL에서 비디오 ID를 추출합니다.

    지원하는 URL 형식:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    - https://www.youtube.com/v/VIDEO_ID

    Args:
        url (str): YouTube URL

    Returns:
        str: YouTube 비디오 ID (11자리 영숫자)
        None: 유효하지 않은 URL인 경우

    Examples:
        >>> extract_youtube_id('https://www.youtube.com/watch?v=dQw4w9WgXcQ')
        'dQw4w9WgXcQ'
        >>> extract_youtube_id('https://youtu.be/dQw4w9WgXcQ')
        'dQw4w9WgXcQ'
    """
    if not url:
        return None

    # URL 파싱
    parsed_url = urlparse(url)

    # youtu.be 단축 URL
    if parsed_url.hostname in ('youtu.be', 'www.youtu.be'):
        return parsed_url.path[1:]  # '/' 제거

    # youtube.com URL
    if parsed_url.hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
        # watch?v=VIDEO_ID 형식
        if parsed_url.path == '/watch':
            query_params = parse_qs(parsed_url.query)
            return query_params.get('v', [None])[0]

        # embed/VIDEO_ID 또는 v/VIDEO_ID 형식
        if parsed_url.path.startswith(('/embed/', '/v/')):
            return parsed_url.path.split('/')[2]

    # 정규표현식으로 마지막 시도
    pattern = r'(?:v=|/v/|/embed/|youtu\.be/)([a-zA-Z0-9_-]{11})'
    match = re.search(pattern, url)
    if match:
        return match.group(1)

    return None
