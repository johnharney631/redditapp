import streamlit as st
from db.database import init_db, SessionLocal
from db.models import Post, Comment, Submission
from config import SUBREDDITS

# Initialize database on startup
init_db()

st.set_page_config(
    page_title="Reddit Monitor",
    page_icon="📊",
    layout="wide",
)

st.title("Reddit Monitor Dashboard")
st.markdown("Monitor and submit to **r/LocalLLaMA** and **r/LangChain**")

# Overview stats
st.header("Overview")

db = SessionLocal()
try:
    total_posts = db.query(Post).count()
    total_comments = db.query(Comment).count()
    total_submissions = db.query(Submission).count()
    successful_submissions = db.query(Submission).filter(Submission.status == "success").count()
finally:
    db.close()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Posts Monitored", total_posts)

with col2:
    st.metric("Comments Stored", total_comments)

with col3:
    st.metric("Your Submissions", total_submissions)

with col4:
    st.metric("Successful Posts", successful_submissions)

st.divider()

# Quick links
st.header("Monitored Subreddits")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### r/LocalLLaMA")
    st.markdown("Discussion about locally running LLMs")
    st.link_button("Visit Subreddit", "https://www.reddit.com/r/LocalLLaMA/")

with col2:
    st.markdown("### r/LangChain")
    st.markdown("LangChain framework discussion")
    st.link_button("Visit Subreddit", "https://www.reddit.com/r/LangChain/")

st.divider()

# Navigation help
st.header("Navigation")
st.markdown("""
- **Monitor**: View and refresh posts from both subreddits
- **Submit**: Create and submit new posts
- **History**: View your submission history
""")

# Footer
st.divider()
st.caption("Use the sidebar to navigate between pages.")
