# CS Site API 명세서

## 목차
1. [개요](#개요)
2. [인증 (Authentication)](#인증-authentication)
3. [논문 (Papers)](#논문-papers)
4. [추천 (Recommendation)](#추천-recommendation)
5. [리뷰 (Review)](#리뷰-review)
6. [북마크 (Bookmark)](#북마크-bookmark)
7. [에러 처리](#에러-처리)

---

## 개요

### Base URL
```
https://api.example.com
```

### 공통 헤더
```
Content-Type: application/json
Authorization: Bearer {access_token}
```

### 인증 방식
- Google OAuth 2.0 사용
- 인증이 필요한 엔드포인트는 `Authorization` 헤더에 액세스 토큰 필수

---

## 인증 (Authentication)

### 1. Google 로그인 URL 요청

Google OAuth 로그인 페이지 URL을 반환합니다.

**Endpoint**
```
GET /api/auth/google/
```

**Response**
```json
{
  "authorization_url": "https://accounts.google.com/o/oauth2/v2/auth?..."
}
```

**Status Code**
- `200 OK`: 성공

---

### 2. Google OAuth 콜백 처리

Google OAuth 인증 후 액세스 토큰을 발급합니다.

**Endpoint**
```
GET /api/auth/google/callback/
```

**Query Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| code | string | ✅ | Google에서 발급한 인증 코드 |

**Response**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "user@gmail.com",
    "name": "홍길동"
  }
}
```

**Status Code**
- `200 OK`: 로그인 성공
- `400 Bad Request`: 잘못된 인증 코드
- `500 Internal Server Error`: 서버 오류

---

### 3. 로그아웃

**Endpoint**
```
POST /api/auth/logout/
```

**Headers**
```
Authorization: Bearer {access_token}
```

**Response**
```json
{
  "message": "Successfully logged out"
}
```

**Status Code**
- `200 OK`: 로그아웃 성공
- `401 Unauthorized`: 인증 필요

---

### 4. 내 정보 조회

현재 로그인한 사용자의 프로필 정보를 조회합니다.

**Endpoint**
```
GET /api/auth/me/
```

**Headers**
```
Authorization: Bearer {access_token}
```

**Response**
```json
{
  "id": 1,
  "email": "user@gmail.com",
  "name": "홍길동",
  "picture": "https://lh3.googleusercontent.com/...",
  "created_at": "2025-01-10T12:30:00Z"
}
```

**Status Code**
- `200 OK`: 조회 성공
- `401 Unauthorized`: 인증 필요

---

## 논문 (Papers)

### 1. 논문 목록 조회

논문 목록을 페이지네이션으로 조회합니다.

**Endpoint**
```
GET /api/papers/
```

**Query Parameters**
| 파라미터 | 타입 | 필수 | 기본값 | 설명 |
|---------|------|------|--------|------|
| page | integer | ❌ | 1 | 페이지 번호 |
| category | string | ❌ | - | 카테고리 필터 (예: cs.AI, cs.CL) |
| topic | string | ❌ | - | 토픽 필터 (예: Transformer) |

**Example Request**
```
GET /api/papers/?page=2&category=cs.AI&topic=Transformer
```

**Response**
```json
{
  "count": 123,
  "next": "https://api.example.com/api/papers/?page=3",
  "previous": "https://api.example.com/api/papers/?page=1",
  "results": [
    {
      "id": 1,
      "title": "Attention Is All You Need",
      "authors": "Vaswani et al.",
      "summary": "이 논문은 Transformer 아키텍처를 제안합니다...",
      "published_at": "2017-06-01",
      "category": "cs.CL",
      "topics": ["Transformer", "Attention"]
    }
  ]
}
```

**Status Code**
- `200 OK`: 조회 성공
- `400 Bad Request`: 잘못된 파라미터

---

### 2. 논문 상세 조회

특정 논문의 상세 정보를 조회합니다.

**Endpoint**
```
GET /api/papers/{id}/
```

**Path Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| id | integer | ✅ | 논문 ID |

**Example Request**
```
GET /api/papers/1/
```

**Response**
```json
{
  "id": 1,
  "title": "Attention Is All You Need",
  "authors": "Vaswani et al.",
  "summary": "원본 abstract 내용...",
  "url": "https://arxiv.org/abs/1706.03762",
  "published_at": "2017-06-01",
  "category": "cs.CL",
  "topics": ["Transformer", "Attention"]
}
```

**Status Code**
- `200 OK`: 조회 성공
- `404 Not Found`: 논문을 찾을 수 없음

---

### 3. 난이도별 요약 조회

논문을 난이도별로 요약된 내용을 조회합니다.

**Endpoint**
```
GET /api/papers/{id}/summary
```

**Path Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| id | integer | ✅ | 논문 ID |

**Query Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| level | string | ✅ | 난이도 (basic, intermediate, advanced) |

**Example Request**
```
GET /api/papers/1/summary?level=basic
```

**Response**
```json
{
  "paper_id": 1,
  "level": "basic",
  "content": "이 논문은 Transformer라는 새로운 신경망 구조를 제안합니다. 기존의 RNN이나 CNN을 사용하지 않고, Attention 메커니즘만으로 번역 작업을 수행할 수 있음을 보여줍니다..."
}
```

**Status Code**
- `200 OK`: 조회 성공
- `400 Bad Request`: 잘못된 level 값
- `404 Not Found`: 논문 또는 요약을 찾을 수 없음

**Valid Level Values**
- `basic`: 초급 수준 요약
- `intermediate`: 중급 수준 요약
- `advanced`: 고급 수준 요약

---

## 추천 (Recommendation)

### 1. 논문 추천 요청

YouTube URL 또는 PDF 파일을 기반으로 관련 논문을 추천합니다.

**Endpoint**
```
POST /api/recommend/
```

**Request Body (YouTube URL 방식)**
```json
{
  "youtube_url": "https://youtube.com/watch?v=abc123",
  "pdf_file": null
}
```

**Request Body (PDF 파일 방식)**
```json
{
  "youtube_url": null,
  "pdf_file": "base64_encoded_pdf_string"
}
```

**Validation Rules**
- `youtube_url`과 `pdf_file` 중 **하나는 반드시 제공**
- 두 필드를 동시에 제공할 수 없음

**Response**
```json
{
  "results": [
    {
      "id": 12,
      "title": "BERT: Pre-training of Deep Bidirectional Transformers",
      "score": 0.87
    },
    {
      "id": 92,
      "title": "Language Models are Few-Shot Learners",
      "score": 0.82
    },
    {
      "id": 45,
      "title": "Attention Is All You Need",
      "score": 0.79
    }
  ]
}
```

**Response Fields**
- `score`: 추천 점수 (0~1 사이의 값, 높을수록 관련성 높음)
- 결과는 점수 내림차순으로 정렬됨

**Status Code**
- `200 OK`: 추천 성공
- `400 Bad Request`: 잘못된 요청 (필수 필드 누락 등)
- `500 Internal Server Error`: 추천 처리 중 오류

---

## 리뷰 (Review)

### 1. 리뷰 작성

논문에 대한 리뷰를 작성합니다. (로그인 필요)

**Endpoint**
```
POST /api/reviews/
```

**Headers**
```
Authorization: Bearer {access_token}
```

**Request Body**
```json
{
  "paper_id": 1,
  "rating": 5,
  "comment": "아주 좋은 논문입니다. Transformer의 핵심 개념이 잘 설명되어 있습니다."
}
```

**Request Fields**
| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| paper_id | integer | ✅ | 논문 ID |
| rating | integer | ✅ | 평점 (1~5) |
| comment | string | ✅ | 리뷰 내용 (최대 1000자) |

**Validation Rules**
- `rating`: 1~5 사이의 정수
- `comment`: 최대 1000자

**Response**
```json
{
  "id": 1,
  "paper_id": 1,
  "user": {
    "id": 5,
    "name": "홍길동"
  },
  "rating": 5,
  "comment": "아주 좋은 논문입니다. Transformer의 핵심 개념이 잘 설명되어 있습니다.",
  "created_at": "2025-01-10T12:30:00Z"
}
```

**Status Code**
- `201 Created`: 리뷰 생성 성공
- `400 Bad Request`: 잘못된 요청 (유효성 검증 실패)
- `401 Unauthorized`: 인증 필요
- `404 Not Found`: 논문을 찾을 수 없음

---

### 2. 논문 리뷰 목록 조회

특정 논문의 모든 리뷰를 조회합니다.

**Endpoint**
```
GET /api/papers/{id}/reviews/
```

**Path Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| id | integer | ✅ | 논문 ID |

**Example Request**
```
GET /api/papers/12/reviews/
```

**Response**
```json
{
  "paper_id": 12,
  "review_count": 2,
  "average_rating": 4.5,
  "reviews": [
    {
      "id": 1,
      "user": {
        "id": 5,
        "name": "홍길동"
      },
      "rating": 5,
      "comment": "훌륭한 논문입니다.",
      "created_at": "2025-01-10T12:30:00Z"
    },
    {
      "id": 2,
      "user": {
        "id": 7,
        "name": "김철수"
      },
      "rating": 4,
      "comment": "좋은 내용이지만 조금 어렵습니다.",
      "created_at": "2025-01-11T09:15:00Z"
    }
  ]
}
```

**Status Code**
- `200 OK`: 조회 성공
- `404 Not Found`: 논문을 찾을 수 없음

---

## 북마크 (Bookmark)

### 1. 북마크 추가

논문을 북마크에 추가합니다. (로그인 필요)

**Endpoint**
```
POST /api/bookmarks/
```

**Headers**
```
Authorization: Bearer {access_token}
```

**Request Body**
```json
{
  "paper_id": 1
}
```

**Response**
```json
{
  "id": 10,
  "paper_id": 1,
  "user_id": 3,
  "created_at": "2025-01-12T09:23:00Z"
}
```

**Status Code**
- `201 Created`: 북마크 추가 성공
- `400 Bad Request`: 이미 북마크된 논문 (중복 방지)
- `401 Unauthorized`: 인증 필요
- `404 Not Found`: 논문을 찾을 수 없음

---

### 2. 북마크 삭제

북마크를 삭제합니다. (로그인 필요)

**Endpoint**
```
DELETE /api/bookmarks/{bookmark_id}/
```

**Headers**
```
Authorization: Bearer {access_token}
```

**Path Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| bookmark_id | integer | ✅ | 북마크 ID |

**Response**
```json
{
  "message": "Bookmark deleted successfully"
}
```

**Status Code**
- `200 OK`: 삭제 성공
- `401 Unauthorized`: 인증 필요
- `403 Forbidden`: 다른 사용자의 북마크 삭제 시도
- `404 Not Found`: 북마크를 찾을 수 없음

---

### 3. 사용자 북마크 목록 조회

특정 사용자의 북마크 목록을 조회합니다.

**Endpoint**
```
GET /api/users/{id}/bookmarks/
```

**Path Parameters**
| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| id | integer | ✅ | 사용자 ID |

**Example Request**
```
GET /api/users/3/bookmarks/
```

**Response**
```json
{
  "user_id": 3,
  "bookmark_count": 2,
  "bookmarks": [
    {
      "id": 10,
      "paper": {
        "id": 1,
        "title": "Attention Is All You Need",
        "authors": "Vaswani et al.",
        "category": "cs.CL"
      },
      "created_at": "2025-01-12T09:23:00Z"
    },
    {
      "id": 15,
      "paper": {
        "id": 12,
        "title": "BERT",
        "authors": "Devlin et al.",
        "category": "cs.CL"
      },
      "created_at": "2025-01-13T14:30:00Z"
    }
  ]
}
```

**Status Code**
- `200 OK`: 조회 성공
- `404 Not Found`: 사용자를 찾을 수 없음

---

## 에러 처리

### HTTP Status Codes

| Status Code | 설명 |
|-------------|------|
| 200 OK | 요청 성공 |
| 201 Created | 리소스 생성 성공 |
| 400 Bad Request | 잘못된 요청 (유효성 검증 실패) |
| 401 Unauthorized | 인증 필요 |
| 403 Forbidden | 권한 없음 |
| 404 Not Found | 리소스를 찾을 수 없음 |
| 500 Internal Server Error | 서버 오류 |

### 에러 응답 형식

모든 에러는 다음과 같은 형식으로 반환됩니다:

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "요청이 올바르지 않습니다.",
    "details": {
      "field": "paper_id",
      "reason": "paper_id is required"
    }
  }
}
```

### 에러 코드 목록

| 코드 | 설명 |
|------|------|
| INVALID_REQUEST | 잘못된 요청 |
| UNAUTHORIZED | 인증 실패 |
| FORBIDDEN | 권한 없음 |
| NOT_FOUND | 리소스를 찾을 수 없음 |
| VALIDATION_ERROR | 유효성 검증 실패 |
| DUPLICATE_ENTRY | 중복된 데이터 |
| SERVER_ERROR | 서버 내부 오류 |

### 예제

**400 Bad Request - 필수 필드 누락**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "필수 필드가 누락되었습니다.",
    "details": {
      "field": "rating",
      "reason": "rating is required"
    }
  }
}
```

**401 Unauthorized - 토큰 만료**
```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "액세스 토큰이 만료되었습니다.",
    "details": {
      "reason": "Token has expired"
    }
  }
}
```

**404 Not Found - 리소스 없음**
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "요청한 논문을 찾을 수 없습니다.",
    "details": {
      "resource": "paper",
      "id": 999
    }
  }
}
```
