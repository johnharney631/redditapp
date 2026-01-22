import streamlit as st
from db.database import SessionLocal
from reddit.submit import RedditSubmitter
from config import SUBREDDITS

st.set_page_config(page_title="Submit", page_icon="✏️", layout="wide")

st.title("Submit a Post")
st.markdown("Create and submit a new post to r/LocalLLaMA or r/LangChain")

# Warning
st.warning(
    "Make sure you follow each subreddit's rules before posting. "
    "Test submissions can be made to r/test first."
)

st.divider()

# Submission form
with st.form("submission_form"):
    st.subheader("New Post")

    # Subreddit selection
    subreddit_options = SUBREDDITS + ["test"]  # Include test subreddit
    subreddit = st.selectbox(
        "Target Subreddit",
        options=subreddit_options,
        help="Select which subreddit to post to. Use 'test' for testing.",
    )

    # Post type
    post_type = st.radio(
        "Post Type",
        options=["self", "link"],
        format_func=lambda x: "Text Post" if x == "self" else "Link Post",
        horizontal=True,
    )

    # Title
    title = st.text_input(
        "Title",
        max_chars=300,
        help="Post title (max 300 characters)",
    )

    # Content based on post type
    if post_type == "self":
        content = st.text_area(
            "Content",
            height=200,
            help="Post body text (markdown supported)",
        )
        url = None
    else:
        content = None
        url = st.text_input(
            "URL",
            help="Link URL to share",
        )

    # Submit button
    submitted = st.form_submit_button("Submit Post", type="primary")

    if submitted:
        # Validation
        if not title:
            st.error("Please enter a title.")
        elif post_type == "self" and not content:
            st.error("Please enter post content.")
        elif post_type == "link" and not url:
            st.error("Please enter a URL.")
        else:
            # Confirm before submitting
            st.session_state["pending_submission"] = {
                "subreddit": subreddit,
                "title": title,
                "content": content,
                "url": url,
                "post_type": post_type,
            }

# Confirmation dialog
if "pending_submission" in st.session_state:
    st.divider()
    st.subheader("Confirm Submission")

    pending = st.session_state["pending_submission"]

    st.markdown(f"**Subreddit:** r/{pending['subreddit']}")
    st.markdown(f"**Title:** {pending['title']}")
    st.markdown(f"**Type:** {'Text Post' if pending['post_type'] == 'self' else 'Link Post'}")

    if pending["post_type"] == "self":
        with st.expander("Preview Content"):
            st.markdown(pending["content"])
    else:
        st.markdown(f"**URL:** {pending['url']}")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Confirm & Submit", type="primary"):
            with st.spinner("Submitting to Reddit..."):
                db = SessionLocal()
                try:
                    submitter = RedditSubmitter()
                    result = submitter.submit_post(
                        db=db,
                        subreddit=pending["subreddit"],
                        title=pending["title"],
                        content=pending["content"],
                        url=pending["url"],
                        post_type=pending["post_type"],
                    )

                    if result.status == "success":
                        st.success(f"Post submitted successfully! ID: {result.reddit_id}")
                        st.link_button(
                            "View Post",
                            f"https://www.reddit.com/r/{pending['subreddit']}/comments/{result.reddit_id}",
                        )
                    else:
                        st.error(f"Submission failed: {result.error_message}")

                except Exception as e:
                    st.error(f"Error: {e}")
                finally:
                    db.close()

            del st.session_state["pending_submission"]

    with col2:
        if st.button("Cancel"):
            del st.session_state["pending_submission"]
            st.rerun()

# Tips
st.divider()
st.subheader("Posting Tips")
st.markdown("""
**r/LocalLLaMA:**
- Share benchmarks, model comparisons, and setup guides
- Ask questions about running LLMs locally
- Share interesting discoveries or configurations

**r/LangChain:**
- Share projects built with LangChain
- Ask questions about implementation
- Discuss best practices and patterns
""")
