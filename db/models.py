from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Index
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reddit_id = Column(String(20), unique=True, nullable=False, index=True)
    subreddit = Column(String(100), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    author = Column(String(100))
    selftext = Column(Text)
    url = Column(String(2000))
    score = Column(Integer, default=0)
    upvote_ratio = Column(Float)
    num_comments = Column(Integer, default=0)
    created_utc = Column(DateTime, nullable=False)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    is_self = Column(Integer, default=1)  # 1 for self post, 0 for link

    __table_args__ = (
        Index("ix_posts_subreddit_created", "subreddit", "created_utc"),
    )


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reddit_id = Column(String(20), unique=True, nullable=False, index=True)
    post_reddit_id = Column(String(20), nullable=False, index=True)
    subreddit = Column(String(100), nullable=False, index=True)
    author = Column(String(100))
    body = Column(Text)
    score = Column(Integer, default=0)
    created_utc = Column(DateTime, nullable=False)
    fetched_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_comments_post_created", "post_reddit_id", "created_utc"),
    )


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reddit_id = Column(String(20), index=True)
    subreddit = Column(String(100), nullable=False)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    url = Column(String(2000))
    post_type = Column(String(20), default="self")  # "self" or "link"
    submitted_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="pending")  # pending, success, failed
    error_message = Column(Text)
