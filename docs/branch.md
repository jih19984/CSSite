# 브랜치 전략 (Branch Strategy)

## 브랜치 구조

```
main (master)
└─ develop
   ├─ backend/[type]/[description]
   └─ frontend/[type]/[description]
```

## 주요 브랜치

### `main` (또는 `master`)
- **목적**: 프로덕션 배포 브랜치
- **보호 수준**: Protected (직접 push 금지)
- **병합 소스**: `develop` 브랜치만 병합 가능
- **배포**: 이 브랜치에 병합되면 프로덕션 배포

### `develop`
- **목적**: 개발 통합 브랜치
- **보호 수준**: Protected (PR을 통해서만 병합)
- **병합 소스**: `backend/*`, `frontend/*` 브랜치들
- **테스트**: 개발 환경 배포 및 통합 테스트

## 작업 브랜치 네이밍 규칙

### Backend 작업
```
backend/feature/[기능명]    # 새로운 기능 개발
backend/fix/[수정내용]       # 버그 수정
backend/refactor/[리팩토링명] # 코드 리팩토링
backend/hotfix/[긴급수정]    # 긴급 수정
```

**예시:**
- `backend/feature/user-authentication`
- `backend/fix/database-connection`
- `backend/refactor/api-structure`
- `backend/hotfix/security-patch`

### Frontend 작업
```
frontend/feature/[기능명]    # 새로운 기능 개발
frontend/fix/[수정내용]       # 버그 수정
frontend/refactor/[리팩토링명] # 코드 리팩토링
frontend/hotfix/[긴급수정]    # 긴급 수정
```

**예시:**
- `frontend/feature/login-page`
- `frontend/fix/button-style`
- `frontend/refactor/component-structure`
- `frontend/hotfix/ui-crash`

## 워크플로우

### 1. 새로운 작업 시작

```bash
# 최신 develop 브랜치로 업데이트
git checkout develop
git pull origin develop

# Backend 작업 브랜치 생성
git checkout -b backend/feature/user-profile

# 또는 Frontend 작업 브랜치 생성
git checkout -b frontend/feature/dashboard
```

### 2. 작업 중 커밋

```bash
# 변경사항 확인
git status

# 파일 추가
git add .

# 커밋 (커밋 메시지 규칙 참고)
git commit -m "[feat] 사용자 프로필 API 구현"

# 원격 브랜치에 푸시
git push origin backend/feature/user-profile
```

### 3. Pull Request 생성

1. GitHub/GitLab에서 PR 생성
2. **Base 브랜치**: `develop`
3. **Compare 브랜치**: 작업한 브랜치 (예: `backend/feature/user-profile`)
4. 코드 리뷰 요청
5. 승인 후 `develop`에 병합
6. 작업 브랜치 삭제

### 4. 배포 프로세스

```bash
# develop에서 충분한 테스트 후
# develop → main PR 생성
# 승인 후 병합하면 프로덕션 배포
```

## 커밋 메시지 규칙

```
[type] 커밋 메시지

# type 종류:
[feat]     # 새로운 기능
[fix]      # 버그 수정
[refactor] # 리팩토링
[docs]     # 문서 수정
[chore]    # 기타 작업
[test]     # 테스트 추가/수정
[style]    # 코드 포맷팅
```

**예시:**
- `[feat] 사용자 인증 API 추가`
- `[fix] 로그인 버튼 클릭 오류 수정`
- `[refactor] API 응답 구조 개선`

## 브랜치 관리 규칙

### ✅ DO
- 항상 `develop`에서 새 브랜치 생성
- 작업 완료 후 즉시 PR 생성
- PR 병합 후 로컬 브랜치 삭제
- 작은 단위로 자주 커밋
- 명확한 브랜치명 사용

### ❌ DON'T
- `main`에 직접 push
- `develop`에 직접 push (PR 사용)
- 여러 기능을 하나의 브랜치에서 작업
- 너무 오래된 브랜치 유지
- 모호한 브랜치명 사용 (예: `test`, `temp`)

## 브랜치 삭제

### 로컬 브랜치 삭제
```bash
# 병합 완료된 브랜치 삭제
git branch -d backend/feature/user-profile

# 강제 삭제 (병합되지 않아도)
git branch -D backend/feature/user-profile
```

### 원격 브랜치 삭제
```bash
git push origin --delete backend/feature/user-profile
```

## Hotfix 플로우 (긴급 수정)

프로덕션에서 긴급 수정이 필요한 경우:

```bash
# main에서 hotfix 브랜치 생성
git checkout main
git pull origin main
git checkout -b backend/hotfix/critical-bug

# 수정 작업 후 커밋
git add .
git commit -m "[hotfix] 중요 버그 긴급 수정"
git push origin backend/hotfix/critical-bug

# main으로 PR 생성 후 병합
# 동시에 develop에도 병합하여 동기화 유지
```

## 예시 시나리오

### Backend API 개발
```bash
git checkout develop
git pull origin develop
git checkout -b backend/feature/product-api
# ... 작업 ...
git add .
git commit -m "[feat] 상품 CRUD API 구현"
git push origin backend/feature/product-api
# GitHub에서 PR 생성: backend/feature/product-api → develop
```

### Frontend UI 개발
```bash
git checkout develop
git pull origin develop
git checkout -b frontend/feature/product-list
# ... 작업 ...
git add .
git commit -m "[feat] 상품 목록 페이지 구현"
git push origin frontend/feature/product-list
# GitHub에서 PR 생성: frontend/feature/product-list → develop
```

## 브랜치 보호 설정 (GitHub)

### `main` 브랜치
- Require pull request reviews before merging
- Require status checks to pass before merging
- Do not allow bypassing the above settings

### `develop` 브랜치
- Require pull request reviews before merging
- Require status checks to pass before merging

## 자주 사용하는 Git 명령어

```bash
# 모든 브랜치 확인
git branch -a

# 현재 브랜치 확인
git branch

# 원격 브랜치와 동기화
git fetch --prune

# 병합된 브랜치 확인
git branch --merged

# 병합된 로컬 브랜치 일괄 삭제
git branch --merged | grep -v "\*" | grep -v "main" | grep -v "develop" | xargs -n 1 git branch -d
```

## 참고사항

- 브랜치명은 소문자와 하이픈(-) 사용 권장
- 브랜치명에 이슈 번호 포함 가능 (예: `backend/feature/123-user-auth`)
- 정기적으로 `develop`의 변경사항을 작업 브랜치에 병합하여 충돌 최소화
- 작업 브랜치는 가능한 짧은 주기로 유지 (최대 1-2주)
