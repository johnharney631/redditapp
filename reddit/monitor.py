from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .client import get_reddit_client
from db.models import Post, Comment


class RedditMonitor:
    """Monitor subreddits for posts and comments."""

    def __init__(self, subreddits: list[str]):
        self.subreddits = subreddits
        self.reddit = get_reddit_client(read_only=True)

    def fetch_posts(
        self,
        db: Session,
        sort: str = "new",
        limit: int = 25,
        subreddit_filter: Optional[str] = None,
    ) -> list[Post]:
        """
        Fetch posts from monitored subreddits and store in database.

        Args:
            db: Database session
            sort: Sort type - "new", "hot", "top", "rising"
            limit: Number of posts to fetch per subreddit
            subreddit_filter: Optional - only fetch from this subreddit

        Returns:
            List of Post objects (new and existing)
        """
        subreddits = [subreddit_filter] if subreddit_filter else self.subreddits
        posts = []

        for sub_name in subreddits:
            subreddit = self.reddit.subreddit(sub_name)

            if sort == "new":
                submissions = subreddit.new(limit=limit)
            elif sort == "hot":
                submissions = subreddit.hot(limit=limit)
            elif sort == "top":
                submissions = subreddit.top(limit=limit, time_filter="day")
            elif sort == "rising":
                submissions = subreddit.rising(limit=limit)
            else:
                submissions = subreddit.new(limit=limit)

            for submission in submissions:
                existing = db.query(Post).filter(Post.reddit_id == submission.id).first()

                if existing:
                    # Update existing post with latest data
                    existing.score = submission.score
                    existing.upvote_ratio = submission.upvote_ratio
                    existing.num_comments = submission.num_comments
                    existing.fetched_at = datetime.utcnow()
                    posts.append(existing)
                else:
                    # Create new post
                    post = Post(
                        reddit_id=submission.id,
                        subreddit=sub_name,
                        title=submission.title,
                        author=str(submission.author) if submission.author else "[deleted]",
                        selftext=submission.selftext if submission.is_self else None,
                        url=submission.url,
                        score=submission.score,
                        upvote_ratio=submission.upvote_ratio,
                        num_comments=submission.num_comments,
                        created_utc=datetime.utcfromtimestamp(submission.created_utc),
                        is_self=1 if submission.is_self else 0,
                    )
                    db.add(post)
                    posts.append(post)

            db.commit()

        return posts

    def fetch_comments(
        self,
        db: Session,
        post_reddit_id: str,
        limit: int = 50,
    ) -> list[Comment]:
        """
        Fetch comments for a specific post.

        Args:
            db: Database session
            post_reddit_id: Reddit ID of the post
            limit: Maximum number of comments to fetch

        Returns:
            List of Comment objects
        """
        submission = self.reddit.submission(id=post_reddit_id)
        submission.comments.replace_more(limit=0)
        comments = []

        for reddit_comment in submission.comments.list()[:limit]:
            existing = db.query(Comment).filter(
                Comment.reddit_id == reddit_comment.id
            ).first()

            if existing:
                existing.score = reddit_comment.score
                existing.fetched_at = datetime.utcnow()
                comments.append(existing)
            else:
                comment = Comment(
                    reddit_id=reddit_comment.id,
                    post_reddit_id=post_reddit_id,
                    subreddit=submission.subreddit.display_name,
                    author=str(reddit_comment.author) if reddit_comment.author else "[deleted]",
                    body=reddit_comment.body,
                    score=reddit_comment.score,
                    created_utc=datetime.utcfromtimestamp(reddit_comment.created_utc),
                )
                db.add(comment)
                comments.append(comment)

        db.commit()
        return comments

    def get_stored_posts(
        self,
        db: Session,
        subreddit_filter: Optional[str] = None,
        limit: int = 100,
    ) -> list[Post]:
        """
        Get posts from the database.

        Args:
            db: Database session
            subreddit_filter: Optional - filter by subreddit
            limit: Maximum number of posts to return

        Returns:
            List of Post objects
        """
        query = db.query(Post)

        if subreddit_filter:
            query = query.filter(Post.subreddit == subreddit_filter)

        return query.order_by(desc(Post.created_utc)).limit(limit).all()

    def get_stored_comments(
        self,
        db: Session,
        post_reddit_id: str,
    ) -> list[Comment]:
        """
        Get comments for a post from the database.

        Args:
            db: Database session
            post_reddit_id: Reddit ID of the post

        Returns:
            List of Comment objects
        """
        return (
            db.query(Comment)
            .filter(Comment.post_reddit_id == post_reddit_id)
            .order_by(desc(Comment.score))
            .all()
        )
