# Oops! AI Backend API Documentation

> **Base URL:** `http://localhost:8000`
> **Swagger UI:** `http://localhost:8000/docs`

---

## 서버 실행 방법

```bash
cd Spaghetti_AI
source .venv/bin/activate
uvicorn main:app --reload --port 8000
```

---

## 1. 프론트엔드 CRUD API

프론트엔드에서 직접 호출하는 엔드포인트입니다. 모든 응답은 JSON 형식입니다.

---

### 1-1. 피드 조회 (AI 랭킹 적용)

게시물 목록을 **AI 랭킹 알고리즘**이 적용된 순서로 반환합니다.
내부적으로 Wilson Score + 시간 감가상각 → ε-Greedy MAB 밸런싱을 거칩니다.

| 항목 | 값 |
|---|---|
| **Method** | `GET` |
| **URL** | `/api/posts` |
| **Query Params** | `mode` (optional): `"spaghetti"` 또는 `"404"` |

**요청 예시:**
```
GET /api/posts?mode=spaghetti
```

**응답 (200 OK):**
```json
[
  {
    "id": "3",
    "author": {
      "id": "u3",
      "username": "aaaa_dev",
      "avatar": "A",
      "title": "변수명 테러리스트"
    },
    "mode": "spaghetti",
    "content": "let a = 1;\nlet aa = a + 1; ...",
    "caption": "레거시 코드 고고학 중 발견한 유적",
    "timestamp": "8시간 전",
    "reactions": { "f": 567, "felt": 234, "keyboard": 432, "idea": 56 },
    "comments": 4
  },
  {
    "id": "1",
    "author": { "id": "u1", "username": "kim_dev", "avatar": "K", "title": "세그폴트 수집가" },
    "mode": "spaghetti",
    "content": "function 계산하기(x) { ... }",
    "caption": "이거 리팩토링하면 왜 안 돌아가는지 아시는 분?",
    "timestamp": "2시간 전",
    "reactions": { "f": 42, "felt": 89, "keyboard": 156, "idea": 12 },
    "comments": 4
  }
]
```

> **Note:** 반환 순서는 AI가 결정합니다. 반응(keyboard 가중치 5, felt 3, idea 2, f 1) + 시간 감쇠 + MAB 탐색/활용 밸런싱이 적용됩니다.

---

### 1-2. 게시물 작성

| 항목 | 값 |
|---|---|
| **Method** | `POST` |
| **URL** | `/api/posts` |
| **Content-Type** | `application/json` |

**Request Body:**
```json
{
  "id": "p1716012345678",
  "author": {
    "id": "current",
    "username": "dev_user",
    "avatar": "D",
    "title": "초보 개발자"
  },
  "mode": "spaghetti",
  "content": "console.log('hello')",
  "caption": "이게 되네?",
  "timestamp": "방금 전",
  "reactions": { "f": 0, "felt": 0, "keyboard": 0, "idea": 0 },
  "comments": 0
}
```

**응답 (200 OK):** 생성된 게시물 객체 그대로 반환

---

### 1-3. 리액션 추가

| 항목 | 값 |
|---|---|
| **Method** | `POST` |
| **URL** | `/api/posts/{post_id}/reaction` |
| **Query Params** | `reaction` (required): `"f"` \| `"felt"` \| `"keyboard"` \| `"idea"` |

**요청 예시:**
```
POST /api/posts/1/reaction?reaction=keyboard
```

**응답 (200 OK):** 업데이트된 게시물 객체 전체 반환

**에러:**
- `404`: 게시물 없음
- `400`: 유효하지 않은 reaction 타입

---

### 1-4. 댓글 조회

| 항목 | 값 |
|---|---|
| **Method** | `GET` |
| **URL** | `/api/posts/{post_id}/comments` |

**응답 (200 OK):**
```json
[
  {
    "id": "c1",
    "author": { "id": "u5", "username": "react_master", "avatar": "R", "title": "훅 중독자" },
    "content": "이거 의존성 버전 충돌임ㅋㅋ",
    "timestamp": "1시간 전"
  },
  {
    "id": "c2",
    "author": { "id": "u6", "username": "clean_coder", "avatar": "C", "title": "린트 경찰" },
    "content": "변수명이 `a`... 개발자 면허 반납해",
    "timestamp": "45분 전"
  }
]
```

---

### 1-5. 댓글 작성

| 항목 | 값 |
|---|---|
| **Method** | `POST` |
| **URL** | `/api/posts/{post_id}/comments` |
| **Content-Type** | `application/json` |

**Request Body:**
```json
{
  "id": "c1716012345678",
  "author": {
    "id": "current",
    "username": "dev_user",
    "avatar": "D",
    "title": "초보 개발자"
  },
  "content": "ㅋㅋㅋ 이거 공감",
  "timestamp": "방금 전"
}
```

**응답 (200 OK):** 생성된 댓글 객체 반환. 해당 게시물의 `comments` 카운트도 자동 증가합니다.

---

### 1-6. 유사 게시물 추천 (AI TF-IDF)

특정 게시물과 유사한 에러/코드를 가진 다른 게시물을 AI가 찾아줍니다.

| 항목 | 값 |
|---|---|
| **Method** | `GET` |
| **URL** | `/api/posts/{post_id}/similar` |
| **Query Params** | `top_k` (optional, default: 3): 추천 개수 |

**요청 예시:**
```
GET /api/posts/1/similar?top_k=2
```

**응답 (200 OK):**
```json
{
  "similar_posts": [
    {
      "id": "3",
      "author": { "id": "u3", "username": "aaaa_dev", "avatar": "A", "title": "변수명 테러리스트" },
      "mode": "spaghetti",
      "content": "let a = 1; ...",
      "caption": "레거시 코드 고고학 중 발견한 유적",
      "timestamp": "8시간 전",
      "reactions": { "f": 567, "felt": 234, "keyboard": 432, "idea": 56 },
      "comments": 4,
      "similarity_score": 0.1054
    },
    {
      "id": "4",
      "author": { ... },
      "similarity_score": 0.0463
    }
  ]
}
```

> **Note:** 유사도는 TF-IDF (char_wb, ngram 2~4) + Cosine Similarity로 계산됩니다. `similarity_score`는 0~1 사이의 값이며 1에 가까울수록 유사합니다.

---

## 2. AI 전용 API (Backend-to-Backend)

백엔드 서버가 AI 서버로 직접 호출하는 엔드포인트입니다.

---

### 2-1. 메인 피드 랭킹 (MAB + Wilson Score)

| 항목 | 값 |
|---|---|
| **Method** | `POST` |
| **URL** | `/ai/v1/feed/ranking` |

**Request Body:**
```json
{
  "user_id": "user_123",
  "epsilon": 0.2,
  "candidates": [
    {
      "post_id": "post_001",
      "tags": ["Rust", "BorrowChecker"],
      "created_at_hours_ago": 2.5,
      "views": 150,
      "reactions": { "f": 5, "felt": 10, "keyboard": 20, "idea": 0 },
      "comment_velocity": 3.2
    }
  ]
}
```

**응답 (200 OK):**
```json
{
  "status": "success",
  "feed_order": ["post_001", "post_089", "post_012"]
}
```

---

### 2-2. 유사 에러 로그 추천 (TF-IDF)

| 항목 | 값 |
|---|---|
| **Method** | `POST` |
| **URL** | `/ai/v1/recommend/similar` |

**Request Body:**
```json
{
  "target_post": {
    "post_id": "post_001",
    "content": "NullPointerException at line 42"
  },
  "corpus": [
    { "post_id": "post_002", "content": "Segmentation fault (core dumped)" },
    { "post_id": "post_003", "content": "NullPointerException in UserService" }
  ],
  "top_k": 3
}
```

**응답 (200 OK):**
```json
{
  "status": "success",
  "similar_posts": [
    { "post_id": "post_003", "similarity_score": 0.5549 },
    { "post_id": "post_002", "similarity_score": 0.0872 }
  ]
}
```

---

## 3. 데이터 타입 정리

### Post
```typescript
interface Post {
  id: string
  author: Author
  mode: "spaghetti" | "404"
  content: string
  caption: string
  timestamp: string
  reactions: { f: number; felt: number; keyboard: number; idea: number }
  comments: number
}
```

### Author
```typescript
interface Author {
  id: string
  username: string
  avatar: string   // 아바타 이니셜 (1글자)
  title: string    // 칭호
}
```

### Comment
```typescript
interface Comment {
  id: string
  author: Author
  content: string
  timestamp: string
}
```

---

## 4. CORS 설정

현재 모든 Origin을 허용(`*`)하고 있습니다. 프로덕션 배포 시 프론트엔드 도메인만 허용하도록 수정하세요.

## 5. 참고사항

- **In-Memory DB**: 현재 서버 메모리에 데이터를 저장합니다. 서버 재시작 시 목업 데이터로 초기화됩니다.
- **서버 포트**: 기본 `8000`. 프론트엔드에서 `http://localhost:8000`으로 호출하세요.
- **AI 알고리즘**: 피드 조회 시 자동 적용 (Wilson Score → MAB), 유사 게시물은 `/similar` 엔드포인트에서 TF-IDF가 실행됩니다.
