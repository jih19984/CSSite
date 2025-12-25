# CS 지식 큐레이션 플랫폼 (CS Insight Platform)

컴퓨터 과학(CS) 분야의 방대한 논문, PDF 문서, YouTube 영상을 **AI 기반으로 요약 및 분석**하여 사용자 맞춤형 학습 경험을 제공하는 웹 플랫폼입니다.

---

## � 프로젝트 개요
연구 논문이나 기술 문서는 난해하고, 영상 자료는 길이가 길어 핵심을 파악하기 어렵습니다. 본 프로젝트는 **OpenAI GPT-5-mini** 모델과 **RAG(Retrieval-Augmented Generation)** 기술을 활용하여, 사용자의 수준(초급/중급/과급)에 맞춘 **맞춤형 요약**을 제공하고, **퀴즈 및 복습 시스템**을 통해 학습 효과를 극대화합니다.

---

## 🛠 기술 스택 (Tech Stack)

### Fronend
*   **Framework**: Vue 3 (Composition API)
*   **Build Tool**: Vite
*   **Language**: JavaScript (ES6+)
*   **State Management**: Pinia (Store)
*   **Styling**: CSS3, TailwindCSS (Utility-first)
*   **Visuals & Animations**: `Three.js` (3D Objects), `GSAP` (Advanced Animations), `AOS` (Scroll Animations)
*   **Math Rendering**: KaTeX
*   **Auth**: Google OAuth 2.0

### Backend
*   **Framework**: Django REST Framework (DRF)
*   **Database**: PostgreSQL
*   **Vector DB Extension**: `pgvector` (for Embeddings)
*   **Authentication**: JWT (SimpleJWT)
*   **Asynchronous Tasks**: Celery + Redis (for long-running summary generation)
*   **API Documentation**: Swagger (drf-yasg)
*   **Infrastructure**: Docker, Nginx, Gunicorn

### AI & Data
*   **LLM Model**: `gpt-5-mini` (High-performance Summarization)
*   **Embedding Model**: `text-embedding-3-small` (1536 Dimensions)
*   **API Gateway**: GMS (Gateway Management System)

---

## 💾 ERD (Entity Relationship Diagram)

주요 데이터 모델 간의 관계입니다.

```mermaid
erDiagram
    User ||--o{ UserActivityHistory : "logs activity"
    User ||--o{ Bookmark : "bookmarks"
    User ||--o{ Review : "writes"
    
    Paper ||--o{ PaperSummary : "has summaries (Basic/Inter/Adv)"
    Paper ||--o{ Bookmark : "is bookmarked by"
    Paper ||--o{ Review : "is reviewed by"
    Paper }|--|| Category : "belongs to"
    Paper }|--|{ Topic : "has topics"

    Video ||--|| VideoTranscript : "has transcript"
    VideoTranscript ||--o{ TranscriptSummary : "has summaries"

    Document ||--o{ DocumentSummary : "has summaries"
```

### 주요 테이블 설명
1.  **User**: 구글 소셜 로그인 및 이메일 기반 사용자.
2.  **Paper / PaperSummary**: arXiv 논문 메타데이터와 난이도별 요약본. `pgvector`를 이용한 임베딩 벡터 포함.
3.  **Video / Transcript**: YouTube 영상 정보 및 추출된 자막, 그리고 이에 대한 요약.
4.  **Document**: 사용자가 직접 업로드한 PDF 파일 및 텍스트 추출/요약 데이터.
5.  **Review**: 논문에 대한 평점 및 사용자 리뷰.
6.  **UserActivityHistory**: 사용자의 모든 활동 로그(조회, 요약 요청 등)를 기록하여 개인화 추천에 활용.

---

## 🎯 Use Case Diagram

사용자가 플랫폼에서 수행할 수 있는 주요 기능 흐름입니다.

```mermaid
flowchart LR
    User(User)
    
    subgraph Auth
    Login[Social Login / JWT Auth]
    end

    subgraph Content_Consumption
    Search[Search Papers]
    ViewPaper[View Paper Summary (Level-based)]
    ViewVideo[Input YouTube URL -> View Summary]
    UploadPDF[Upload PDF -> View Summary]
    end

    subgraph Interaction
    Review[Write Review / Rate]
    Bookmark[Bookmark Content]
    Quiz[Take Understanding Quiz]
    end

    User --> Login
    Login --> Search
    Login --> ViewVideo
    Login --> UploadPDF
    
    Search --> ViewPaper
    ViewPaper --> Review
    ViewPaper --> Bookmark
    
    ViewVideo --> Bookmark
    UploadPDF --> Bookmark
```

---

## 🤖 AI 기술 활용 (AI Technology)

### 1. 난이도별 맞춤 요약 (Adaptive Summarization)
*   사용자의 지식 수준에 맞춰 **Basic (초보자)**, **Intermediate (전공자)**, **Advanced (전문가)** 3단계로 요약을 생성합니다.
*   **Model**: `gpt-5-mini`
*   **Strict Prompt Engineering**: 할루시네이션(Hallucination) 방지 및 전문 큐레이터 페르소나 적용.

### 2. 벡터 검색 및 추천 (Sementic Search & RecSys)
*   논문, 영상 자막, 문서 내용을 임베딩 벡터(1536차원)로 변환하여 DB에 저장합니다.
*   사용자가 읽은 콘텐츠와 유사한 의미를 가진 논문을 `pgvector`의 코사인 유사도 검색을 통해 추천합니다.

### 3. 대용량 처리 (Large Context Processing)
*   논문 전문(Full Text)이나 긴 영상 자막(Transcript)을 처리하기 위해 긴 컨텍스트 윈도우를 활용하며, 필요시 청크(Chunk) 단위로 분할 처리합니다.

---

## 🌟 핵심 기능 (Core Features)

1.  **논문 큐레이션**: 최신 CS 논문을 매일 업데이트하고, 핵심 내용을 빠르게 파악할 수 있도록 요약 제공.
2.  **YouTube 자막 분석**: 영어로 된 긴 기술 세미나/강의 영상을 한글로 핵심 요약.
3.  **PDF 문서 분석**: 사용자가 소장한 전공 서적이나 문서를 업로드하면 즉시 분석.
4.  **인터랙티브 UI**: 3D 스크롤 효과와 반응형 애니메이션으로 몰입감 있는 사용자 경험 제공.
5.  **학습 관리**: 읽은 논문 히스토리, 북마크, 리뷰 관리를 통한 나만의 지식 보관함.
