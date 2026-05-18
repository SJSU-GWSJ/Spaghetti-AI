from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from datetime import datetime
import uuid

from schemas import (
    PostModel, Author, ReactionData, CommentModel,
    FeedRankingRequest, FeedRankingResponse,
    SimilarRecommendRequest, SimilarRecommendResponse, SimilarPostResult
)
from algorithms.recommender import get_similar_posts
from algorithms.ranker import rank_posts
from algorithms.balancer import mab_feed

app = FastAPI(title="Oops! Hackathon AI Server", version="1.0.0")

# CORS - allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── In-Memory Database ───

POSTS: dict[str, dict] = {}
COMMENTS: dict[str, list[dict]] = {}  # post_id -> list of comments
POST_CREATED: dict[str, datetime] = {}  # post_id -> creation time

def _init_mock_data():
    mock_posts = [
        {
            "id": "1",
            "author": {"id": "u1", "username": "kim_dev", "avatar": "K", "title": "세그폴트 수집가"},
            "mode": "spaghetti",
            "content": 'function 계산하기(x) {\n  // 왜 되는지 모르겠지만 건들지 마세요\n  if (x == null || x == undefined || x == "null" || x == "undefined") {\n    x = x || 0 || "" || null || undefined || x;\n  }\n  let 결과 = "";\n  for (let i = 0; i < 100; i++) {\n    if (i == x) 결과 = i;\n    if (결과 == x) break;\n    // 나중에 고치려다 그냥 살았음\n  }\n  return 결과 ? 결과 : x ? x : 0;\n}',
            "caption": "이거 리팩토링하면 왜 안 돌아가는지 아시는 분?",
            "timestamp": "2시간 전",
            "reactions": {"f": 42, "felt": 89, "keyboard": 156, "idea": 12},
            "comments": 4,
        },
        {
            "id": "2",
            "author": {"id": "u2", "username": "null_hunter", "avatar": "N", "title": "빨간 맛 중독자"},
            "mode": "404",
            "content": 'Exception in thread "main" java.lang.NullPointerException\n    at com.company.service.UserService.getUser(UserService.java:42)\n    at com.company.controller.MainController.handleRequest(MainController.java:156)\n    at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)\n    \nCaused by: java.lang.IllegalStateException: 또 너야...\n    at com.company.repository.UserRepository.findById(UserRepository.java:89)\n    ... 42 more\n\n빌드 실패: 의존성 지옥에 오신 것을 환영합니다',
            "caption": "금요일 저녁 6시 배포 후 상황",
            "timestamp": "5시간 전",
            "reactions": {"f": 234, "felt": 567, "keyboard": 89, "idea": 3},
            "comments": 4,
        },
        {
            "id": "3",
            "author": {"id": "u3", "username": "aaaa_dev", "avatar": "A", "title": "변수명 테러리스트"},
            "mode": "spaghetti",
            "content": 'let a = 1;\nlet aa = a + 1;\nlet aaa = aa + a;\nlet aaaa = aaa + aa + a;\nlet aaaaa = aaaa + aaa + aa + a;\n// TODO: 변수명 정리하기 (2019년 메모)\nfunction ㅁㄴㅇㄹ(ㅋㅋㅋ, ㅎㅎㅎ) {\n  return ㅋㅋㅋ + ㅎㅎㅎ + aaaaa;\n}\n// 이 코드 작성자 퇴사함 ㅋㅋ',
            "caption": "레거시 코드 고고학 중 발견한 유적",
            "timestamp": "8시간 전",
            "reactions": {"f": 567, "felt": 234, "keyboard": 432, "idea": 56},
            "comments": 4,
        },
        {
            "id": "4",
            "author": {"id": "u4", "username": "loop_escape", "avatar": "L", "title": "무한루프 생존자"},
            "mode": "404",
            "content": '[ERROR] FATAL ERROR: CALL_AND_RETRY_LAST Allocation failed\n    - JavaScript heap out of memory\n    \n<--- Last few GCs --->\n[12345:0x12345678] 42424242 ms: Mark-sweep 2048.0 (2048.5) -> 2047.9 (2048.5) MB\n                   last resort GC in old space requested\n\n무한 재귀의 늪에 빠진 당신을 환영합니다\nStack: Maximum call stack size exceeded\n    at recursive(app.js:1:1)\n    at recursive(app.js:1:1)\n    at recursive(app.js:1:1)\n    ... 10000 more lines',
            "caption": "useEffect 안에서 setState 했을 때",
            "timestamp": "어제",
            "reactions": {"f": 123, "felt": 456, "keyboard": 78, "idea": 234},
            "comments": 4,
        },
    ]

    mock_comments = [
        {"id": "c1", "author": {"id": "u5", "username": "react_master", "avatar": "R", "title": "훅 중독자"}, "content": "이거 의존성 버전 충돌임ㅋㅋ", "timestamp": "1시간 전"},
        {"id": "c2", "author": {"id": "u6", "username": "clean_coder", "avatar": "C", "title": "린트 경찰"}, "content": "변수명이 `a`... 개발자 면허 반납해", "timestamp": "45분 전"},
        {"id": "c3", "author": {"id": "u7", "username": "debug_hero", "avatar": "D", "title": "콘솔로그 장인"}, "content": "나도 어제 이거로 4시간 날림", "timestamp": "30분 전"},
        {"id": "c4", "author": {"id": "u8", "username": "senior_dev", "avatar": "S", "title": "레거시 고고학자"}, "content": "ㅋㅋㅋㅋ 이거 내가 5년 전에 짠 코드랑 똑같음", "timestamp": "15분 전"},
    ]

    for p in mock_posts:
        POSTS[p["id"]] = p
        POST_CREATED[p["id"]] = datetime.now()
        COMMENTS[p["id"]] = list(mock_comments)  # shallow copy per post

_init_mock_data()


# ─── Utility ───

def _hours_ago(post_id: str) -> float:
    created = POST_CREATED.get(post_id)
    if not created:
        return 24.0
    delta = (datetime.now() - created).total_seconds() / 3600
    return max(delta, 0.1)


# ─── CRUD API Endpoints ───

@app.get("/api/posts")
async def get_posts(mode: Optional[str] = Query(None)):
    """Get posts filtered by mode, ranked by AI algorithm."""
    posts = list(POSTS.values())
    if mode:
        posts = [p for p in posts if p.get("mode") == mode]
    
    # Update comment counts from COMMENTS store
    for p in posts:
        p["comments"] = len(COMMENTS.get(p["id"], []))
    
    # Build hours map for ranking
    hours_map = {p["id"]: _hours_ago(p["id"]) for p in posts}
    
    # AI Ranking: Wilson Score + Time Decay
    ranked = rank_posts(posts, hours_map)
    
    # MAB Balancing
    feed = mab_feed(ranked, epsilon=0.15)
    
    return feed


@app.post("/api/posts")
async def create_post(post: PostModel):
    """Create a new post."""
    post_dict = post.model_dump()
    post_dict["id"] = post_dict.get("id") or str(uuid.uuid4())[:8]
    POSTS[post_dict["id"]] = post_dict
    POST_CREATED[post_dict["id"]] = datetime.now()
    COMMENTS[post_dict["id"]] = []
    return post_dict


@app.post("/api/posts/{post_id}/reaction")
async def add_reaction(post_id: str, reaction: str = Query(...)):
    """Increment a reaction on a post. reaction = f | felt | keyboard | idea"""
    if post_id not in POSTS:
        raise HTTPException(status_code=404, detail="Post not found")
    valid = {"f", "felt", "keyboard", "idea"}
    if reaction not in valid:
        raise HTTPException(status_code=400, detail=f"Invalid reaction: {reaction}. Must be one of {valid}")
    
    POSTS[post_id]["reactions"][reaction] += 1
    return POSTS[post_id]


@app.get("/api/posts/{post_id}/comments")
async def get_comments(post_id: str):
    """Get comments for a post."""
    if post_id not in POSTS:
        raise HTTPException(status_code=404, detail="Post not found")
    return COMMENTS.get(post_id, [])


@app.post("/api/posts/{post_id}/comments")
async def add_comment(post_id: str, comment: CommentModel):
    """Add a comment to a post."""
    if post_id not in POSTS:
        raise HTTPException(status_code=404, detail="Post not found")
    comment_dict = comment.model_dump()
    comment_dict["id"] = comment_dict.get("id") or f"c{uuid.uuid4().hex[:8]}"
    COMMENTS.setdefault(post_id, []).append(comment_dict)
    POSTS[post_id]["comments"] = len(COMMENTS[post_id])
    return comment_dict


@app.get("/api/posts/{post_id}/similar")
async def get_similar(post_id: str, top_k: int = Query(3)):
    """Get similar posts using TF-IDF cosine similarity."""
    if post_id not in POSTS:
        raise HTTPException(status_code=404, detail="Post not found")
    
    target = POSTS[post_id]
    corpus = [(pid, p["content"]) for pid, p in POSTS.items() if pid != post_id]
    
    if not corpus:
        return {"similar_posts": []}
    
    results = get_similar_posts(
        target_content=target["content"],
        corpus=corpus,
        top_k=top_k
    )
    
    similar = []
    for pid, score in results:
        if pid in POSTS:
            post_data = dict(POSTS[pid])
            post_data["similarity_score"] = round(score, 4)
            similar.append(post_data)
    
    return {"similar_posts": similar}


# ─── Original AI API Endpoints (for backend-to-backend use) ───

@app.post("/ai/v1/feed/ranking", response_model=FeedRankingResponse)
async def rank_feed(request: FeedRankingRequest):
    """Original AI ranking endpoint for backend integration."""
    try:
        candidates_dicts = []
        hours_map = {}
        for c in request.candidates:
            d = {
                "id": c.post_id,
                "reactions": c.reactions.model_dump(),
                "comments": 0,
            }
            candidates_dicts.append(d)
            hours_map[c.post_id] = c.created_at_hours_ago
        
        ranked = rank_posts(candidates_dicts, hours_map)
        feed = mab_feed(ranked, epsilon=request.epsilon)
        feed_order = [p["id"] for p in feed]
        
        return FeedRankingResponse(status="success", feed_order=feed_order)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ai/v1/recommend/similar", response_model=SimilarRecommendResponse)
async def recommend_similar(request: SimilarRecommendRequest):
    """Original AI similarity endpoint for backend integration."""
    try:
        corpus_data = [(post.post_id, post.content) for post in request.corpus]
        results = get_similar_posts(
            target_content=request.target_post.content,
            corpus=corpus_data,
            top_k=request.top_k + 1
        )
        filtered = [
            SimilarPostResult(post_id=pid, similarity_score=round(score, 4))
            for pid, score in results
            if pid != request.target_post.post_id
        ]
        return SimilarRecommendResponse(status="success", similar_posts=filtered[:request.top_k])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
