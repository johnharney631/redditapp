from datetime import datetime
from sqlalchemy.orm import Session
from .client import get_reddit_client
from db.models import Submission


class RedditSubmitter:
    """Submit posts to subreddits."""

    def __init__(self):
        self.reddit = get_reddit_client(read_only=False)

    def submit_post(
        self,
        db: Session,
        subreddit: str,
        title: str,
        content: str = None,
        url: str = None,
        post_type: str = "self",
    ) -> Submission:
        """
        Submit a post to a subreddit.

        Args:
            db: Database session
            subreddit: Subreddit name (without r/)
            title: Post title
            content: Post body (for self posts)
            url: URL (for link posts)
            post_type: "self" for text posts, "link" for link posts

        Returns:
            Submission object with status
        """
        submission_record = Submission(
            subreddit=subreddit,
            title=title,
            content=content,
            url=url,
            post_type=post_type,
            status="pending",
        )
        db.add(submission_record)
        db.commit()

        try:
            target_subreddit = self.reddit.subreddit(subreddit)

            if post_type == "link" and url:
                reddit_submission = target_subreddit.submit(
                    title=title,
                    url=url,
                )
            else:
                reddit_submission = target_subreddit.submit(
                    title=title,
                    selftext=content or "",
                )

            submission_record.reddit_id = reddit_submission.id
            submission_record.status = "success"
            submission_record.submitted_at = datetime.utcnow()

        except Exception as e:
            submission_record.status = "failed"
            submission_record.error_message = str(e)

        db.commit()
        return submission_record

    def get_submission_history(
        self,
        db: Session,
        limit: int = 50,
    ) -> list[Submission]:
        """
        Get submission history from the database.

        Args:
            db: Database session
            limit: Maximum number of submissions to return

        Returns:
            List of Submission objects
        """
        return (
            db.query(Submission)
            .order_by(Submission.submitted_at.desc())
            .limit(limit)
            .all()
        )
