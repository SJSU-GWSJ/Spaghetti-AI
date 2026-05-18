import numpy as np
import scipy.stats as st

def calculate_wilson_score(upvotes: float, total_votes: float, confidence: float = 0.95) -> float:
    """
    Calculate the lower bound of the Wilson Score confidence interval for a Bernoulli parameter.
    """
    if total_votes == 0:
        return 0.0
    
    z = st.norm.ppf(1 - (1 - confidence) / 2)
    p_hat = upvotes / total_votes
    
    left = p_hat + z * z / (2 * total_votes)
    right = z * np.sqrt((p_hat * (1 - p_hat) + z * z / (4 * total_votes)) / total_votes)
    under = 1 + z * z / total_votes
    
    return (left - right) / under

def rank_posts(posts: list, hours_map: dict = None) -> list:
    """
    Rank posts using Wilson Score + Time Decay.
    posts: List of PostModel dicts with reactions (f, felt, keyboard, idea).
    hours_map: dict mapping post_id -> hours_ago (float). If None, no time decay.
    Returns: sorted list of post dicts by score descending.
    """
    if hours_map is None:
        hours_map = {}
    
    scored = []
    for post in posts:
        r = post.get("reactions", {})
        # Weighted reaction score: keyboard(5), felt(3), idea(2), f(1)
        reaction_score = (
            r.get("keyboard", 0) * 5 +
            r.get("felt", 0) * 3 +
            r.get("idea", 0) * 2 +
            r.get("f", 0) * 1
        )
        total_reactions = (
            r.get("keyboard", 0) +
            r.get("felt", 0) +
            r.get("idea", 0) +
            r.get("f", 0)
        )
        max_possible = total_reactions * 5
        wilson = calculate_wilson_score(float(reaction_score), float(max(max_possible, reaction_score)), confidence=0.95)
        
        comment_count = post.get("comments", 0)
        engagement = wilson * 100 + comment_count * 5
        
        age_hours = hours_map.get(post.get("id", ""), 1.0)
        gravity = 1.5
        final_score = engagement / ((age_hours + 2.0) ** gravity)
        
        scored.append((final_score, post))
    
    scored.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in scored]
