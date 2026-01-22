import praw
from config import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    REDDIT_USERNAME,
    REDDIT_PASSWORD,
)

_reddit_instance = None


def get_reddit_client(read_only: bool = False) -> praw.Reddit:
    """
    Get a Reddit client instance.

    Args:
        read_only: If True, creates a read-only client (no username/password needed)

    Returns:
        praw.Reddit instance
    """
    global _reddit_instance

    if _reddit_instance is not None:
        return _reddit_instance

    if read_only:
        _reddit_instance = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT,
        )
    else:
        _reddit_instance = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT,
            username=REDDIT_USERNAME,
            password=REDDIT_PASSWORD,
        )

    return _reddit_instance


def reset_client():
    """Reset the cached client instance."""
    global _reddit_instance
    _reddit_instance = None
