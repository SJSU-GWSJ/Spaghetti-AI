from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_posts_all():
    r = client.get("/api/posts")
    assert r.status_code == 200
    data = r.json()
    print(f"[GET /api/posts] {len(data)} posts returned")
    for p in data:
        print(f"  - {p['id']}: {p['mode']} | reactions: {p['reactions']}")

def test_get_posts_by_mode():
    r = client.get("/api/posts?mode=spaghetti")
    assert r.status_code == 200
    data = r.json()
    print(f"\n[GET /api/posts?mode=spaghetti] {len(data)} posts")
    for p in data:
        assert p["mode"] == "spaghetti"
        print(f"  - {p['id']}: @{p['author']['username']}")

    r = client.get("/api/posts?mode=404")
    assert r.status_code == 200
    data = r.json()
    print(f"\n[GET /api/posts?mode=404] {len(data)} posts")
    for p in data:
        assert p["mode"] == "404"
        print(f"  - {p['id']}: @{p['author']['username']}")

def test_create_post():
    payload = {
        "id": "new_1",
        "author": {"id": "u99", "username": "tester", "avatar": "T", "title": "테스터"},
        "mode": "spaghetti",
        "content": "console.log('hello')\nconsole.log('hello')\nconsole.log('hello')",
        "caption": "이게 되네?",
        "timestamp": "방금 전",
        "reactions": {"f": 0, "felt": 0, "keyboard": 0, "idea": 0},
        "comments": 0
    }
    r = client.post("/api/posts", json=payload)
    assert r.status_code == 200
    print(f"\n[POST /api/posts] Created: {r.json()['id']}")

def test_reaction():
    r = client.post("/api/posts/1/reaction?reaction=keyboard")
    assert r.status_code == 200
    print(f"\n[POST /api/posts/1/reaction?reaction=keyboard] keyboard now: {r.json()['reactions']['keyboard']}")

def test_comments():
    r = client.get("/api/posts/1/comments")
    assert r.status_code == 200
    print(f"\n[GET /api/posts/1/comments] {len(r.json())} comments")

    payload = {
        "id": "c_new",
        "author": {"id": "u99", "username": "tester", "avatar": "T", "title": "테스터"},
        "content": "테스트 댓글입니다!",
        "timestamp": "방금 전"
    }
    r = client.post("/api/posts/1/comments", json=payload)
    assert r.status_code == 200
    print(f"[POST /api/posts/1/comments] Added: {r.json()['content']}")

    r = client.get("/api/posts/1/comments")
    print(f"[GET /api/posts/1/comments] now {len(r.json())} comments")

def test_similar():
    r = client.get("/api/posts/1/similar?top_k=2")
    assert r.status_code == 200
    data = r.json()
    print(f"\n[GET /api/posts/1/similar] {len(data['similar_posts'])} similar posts:")
    for s in data["similar_posts"]:
        print(f"  - {s['id']} (score: {s['similarity_score']})")

def test_ai_ranking():
    payload = {
        "user_id": "u1",
        "epsilon": 0.2,
        "candidates": [
            {"post_id": "p1", "tags": [], "created_at_hours_ago": 1.0, "views": 100,
             "reactions": {"f": 10, "felt": 5, "keyboard": 20, "idea": 2}, "comment_velocity": 2.0},
            {"post_id": "p2", "tags": [], "created_at_hours_ago": 5.0, "views": 50,
             "reactions": {"f": 1, "felt": 1, "keyboard": 1, "idea": 0}, "comment_velocity": 0.1},
        ]
    }
    r = client.post("/ai/v1/feed/ranking", json=payload)
    assert r.status_code == 200
    print(f"\n[POST /ai/v1/feed/ranking] {r.json()}")

def test_ai_similar():
    payload = {
        "target_post": {"post_id": "t1", "content": "NullPointerException at line 42"},
        "corpus": [
            {"post_id": "c1", "content": "NullPointerException in UserService"},
            {"post_id": "c2", "content": "Segmentation fault (core dumped)"},
        ],
        "top_k": 2
    }
    r = client.post("/ai/v1/recommend/similar", json=payload)
    assert r.status_code == 200
    print(f"\n[POST /ai/v1/recommend/similar] {r.json()}")

if __name__ == "__main__":
    test_get_posts_all()
    test_get_posts_by_mode()
    test_create_post()
    test_reaction()
    test_comments()
    test_similar()
    test_ai_ranking()
    test_ai_similar()
    print("\n✅ All tests passed!")
