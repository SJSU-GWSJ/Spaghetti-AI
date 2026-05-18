import random
from typing import List

def mab_feed(ranked_posts: list, epsilon: float = 0.2) -> list:
    """
    Epsilon-Greedy MAB balancer for feed ordering.
    ranked_posts: List of post dicts sorted by score descending.
    epsilon: probability of exploration (showing a fresh/random post).
    Returns: reordered list of post dicts.
    """
    if not ranked_posts:
        return []
    if len(ranked_posts) <= 2:
        return ranked_posts

    final_feed = []
    used = set()
    
    exploit_pool = list(ranked_posts)
    # "New" posts: last 30% of the list (lower-ranked, potentially fresh)
    cutoff = max(1, len(ranked_posts) // 3)
    explore_pool = list(ranked_posts[-cutoff:])
    random.shuffle(explore_pool)
    
    exploit_idx = 0
    explore_idx = 0
    
    while len(final_feed) < len(ranked_posts):
        if random.random() < epsilon and explore_idx < len(explore_pool):
            post = explore_pool[explore_idx]
            explore_idx += 1
            pid = post.get("id", "")
            if pid not in used:
                final_feed.append(post)
                used.add(pid)
        else:
            while exploit_idx < len(exploit_pool):
                post = exploit_pool[exploit_idx]
                exploit_idx += 1
                pid = post.get("id", "")
                if pid not in used:
                    final_feed.append(post)
                    used.add(pid)
                    break
            else:
                # Fallback: drain explore pool
                while explore_idx < len(explore_pool):
                    post = explore_pool[explore_idx]
                    explore_idx += 1
                    pid = post.get("id", "")
                    if pid not in used:
                        final_feed.append(post)
                        used.add(pid)
                        break
    
    return final_feed
