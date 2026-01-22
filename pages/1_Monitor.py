import streamlit as st
import pandas as pd
from datetime import datetime
from db.database import SessionLocal
from db.models import Post
from reddit.monitor import RedditMonitor
from config import SUBREDDITS

st.set_page_config(page_title="Monitor", page_icon="👁️", layout="wide")

st.title("Monitor Subreddits")

# Initialize monitor
monitor = RedditMonitor(SUBREDDITS)

# Sidebar filters
st.sidebar.header("Filters")

subreddit_options = ["All"] + SUBREDDITS
selected_subreddit = st.sidebar.selectbox("Subreddit", subreddit_options)

sort_options = ["new", "hot", "top", "rising"]
selected_sort = st.sidebar.selectbox("Sort by", sort_options)

post_limit = st.sidebar.slider("Posts to fetch", 10, 100, 25)

# Refresh button
if st.sidebar.button("Refresh from Reddit", type="primary"):
    with st.spinner("Fetching posts from Reddit..."):
        db = SessionLocal()
        try:
            subreddit_filter = None if selected_subreddit == "All" else selected_subreddit
            posts = monitor.fetch_posts(
                db,
                sort=selected_sort,
                limit=post_limit,
                subreddit_filter=subreddit_filter,
            )
            st.sidebar.success(f"Fetched {len(posts)} posts!")
        except Exception as e:
            st.sidebar.error(f"Error: {e}")
        finally:
            db.close()

st.divider()

# Display posts
st.header("Recent Posts")

db = SessionLocal()
try:
    subreddit_filter = None if selected_subreddit == "All" else selected_subreddit
    posts = monitor.get_stored_posts(db, subreddit_filter=subreddit_filter, limit=100)

    if not posts:
        st.info("No posts found. Click 'Refresh from Reddit' to fetch posts.")
    else:
        # Convert to DataFrame for display
        post_data = []
        for post in posts:
            post_data.append({
                "Subreddit": f"r/{post.subreddit}",
                "Title": post.title[:80] + "..." if len(post.title) > 80 else post.title,
                "Author": post.author,
                "Score": post.score,
                "Comments": post.num_comments,
                "Created": post.created_utc.strftime("%Y-%m-%d %H:%M"),
                "reddit_id": post.reddit_id,
                "full_title": post.title,
                "selftext": post.selftext,
                "url": post.url,
                "is_self": post.is_self,
            })

        df = pd.DataFrame(post_data)

        # Display as interactive table
        st.dataframe(
            df[["Subreddit", "Title", "Author", "Score", "Comments", "Created"]],
            use_container_width=True,
            hide_index=True,
        )

        # Post detail viewer
        st.divider()
        st.header("Post Details")

        post_titles = {f"{p['Subreddit']} - {p['full_title'][:50]}": p for p in post_data}
        selected_post_key = st.selectbox(
            "Select a post to view details",
            options=list(post_titles.keys()),
        )

        if selected_post_key:
            selected_post = post_titles[selected_post_key]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Score", selected_post["Score"])
            with col2:
                st.metric("Comments", selected_post["Comments"])
            with col3:
                st.metric("Author", selected_post["Author"])

            st.subheader(selected_post["full_title"])

            if selected_post["is_self"] and selected_post["selftext"]:
                st.markdown(selected_post["selftext"][:2000])
            elif not selected_post["is_self"]:
                st.link_button("Open Link", selected_post["url"])

            st.link_button(
                "View on Reddit",
                f"https://www.reddit.com/r/{selected_post['Subreddit'][2:]}/comments/{selected_post['reddit_id']}",
            )

            # Fetch and display comments
            if st.button("Load Comments"):
                with st.spinner("Fetching comments..."):
                    comments = monitor.fetch_comments(
                        db,
                        post_reddit_id=selected_post["reddit_id"],
                        limit=20,
                    )

                    if comments:
                        st.subheader("Comments")
                        for comment in comments[:10]:
                            with st.container():
                                st.markdown(f"**{comment.author}** ({comment.score} points)")
                                st.markdown(comment.body[:500])
                                st.divider()
                    else:
                        st.info("No comments found.")

finally:
    db.close()
