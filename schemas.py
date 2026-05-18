from pydantic import BaseModel, Field
from typing import List, Optional

class Author(BaseModel):
    id: str
    username: str
    avatar: str
    title: str

class ReactionData(BaseModel):
    f: int = 0
    felt: int = 0
    keyboard: int = 0
    idea: int = 0

class PostModel(BaseModel):
    id: str
    author: Author
    mode: str
    content: str
    caption: str
    timestamp: str
    reactions: ReactionData
    comments: int = 0

class CommentModel(BaseModel):
    id: str
    author: Author
    content: str
    timestamp: str

class CandidatePost(BaseModel):
    post_id: str
    tags: List[str] = []
    created_at_hours_ago: float
    views: int = 0
    reactions: ReactionData
    comment_velocity: float = 0.0

class FeedRankingRequest(BaseModel):
    user_id: str
    epsilon: float = Field(0.2, ge=0.0, le=1.0)
    candidates: List[CandidatePost]

class FeedRankingResponse(BaseModel):
    status: str
    feed_order: List[str]

class TargetPost(BaseModel):
    post_id: str
    content: str

class CorpusPost(BaseModel):
    post_id: str
    content: str

class SimilarRecommendRequest(BaseModel):
    target_post: TargetPost
    corpus: List[CorpusPost]
    top_k: int = 3

class SimilarPostResult(BaseModel):
    post_id: str
    similarity_score: float

class SimilarRecommendResponse(BaseModel):
    status: str
    similar_posts: List[SimilarPostResult]
