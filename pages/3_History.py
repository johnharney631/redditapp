import streamlit as st
import pandas as pd
from db.database import SessionLocal
from reddit.submit import RedditSubmitter

st.set_page_config(page_title="History", page_icon="📜", layout="wide")

st.title("Submission History")
st.markdown("View all posts you've submitted through this app")

st.divider()

# Fetch submission history
db = SessionLocal()
try:
    submitter = RedditSubmitter()
    submissions = submitter.get_submission_history(db, limit=100)

    if not submissions:
        st.info("No submissions yet. Go to the Submit page to create your first post!")
    else:
        # Summary stats
        col1, col2, col3 = st.columns(3)

        total = len(submissions)
        successful = sum(1 for s in submissions if s.status == "success")
        failed = sum(1 for s in submissions if s.status == "failed")

        with col1:
            st.metric("Total Submissions", total)
        with col2:
            st.metric("Successful", successful)
        with col3:
            st.metric("Failed", failed)

        st.divider()

        # Filter by status
        status_filter = st.selectbox(
            "Filter by status",
            options=["All", "success", "failed", "pending"],
        )

        filtered = submissions
        if status_filter != "All":
            filtered = [s for s in submissions if s.status == status_filter]

        # Display as table
        if filtered:
            data = []
            for sub in filtered:
                data.append({
                    "Subreddit": f"r/{sub.subreddit}",
                    "Title": sub.title[:50] + "..." if len(sub.title) > 50 else sub.title,
                    "Type": sub.post_type,
                    "Status": sub.status,
                    "Submitted": sub.submitted_at.strftime("%Y-%m-%d %H:%M") if sub.submitted_at else "N/A",
                    "reddit_id": sub.reddit_id,
                    "full_title": sub.title,
                    "content": sub.content,
                    "url": sub.url,
                    "error": sub.error_message,
                })

            df = pd.DataFrame(data)

            # Color code status
            def color_status(val):
                if val == "success":
                    return "background-color: #d4edda"
                elif val == "failed":
                    return "background-color: #f8d7da"
                return ""

            st.dataframe(
                df[["Subreddit", "Title", "Type", "Status", "Submitted"]].style.applymap(
                    color_status, subset=["Status"]
                ),
                use_container_width=True,
                hide_index=True,
            )

            # Detail view
            st.divider()
            st.subheader("Submission Details")

            submission_titles = {f"{d['Subreddit']} - {d['full_title'][:40]}": d for d in data}
            selected_key = st.selectbox(
                "Select a submission",
                options=list(submission_titles.keys()),
            )

            if selected_key:
                selected = submission_titles[selected_key]

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown(f"**Subreddit:** {selected['Subreddit']}")
                    st.markdown(f"**Type:** {selected['Type']}")
                    st.markdown(f"**Status:** {selected['Status']}")
                    st.markdown(f"**Submitted:** {selected['Submitted']}")

                with col2:
                    if selected["reddit_id"]:
                        st.link_button(
                            "View on Reddit",
                            f"https://www.reddit.com/r/{selected['Subreddit'][2:]}/comments/{selected['reddit_id']}",
                        )

                st.subheader("Title")
                st.markdown(selected["full_title"])

                if selected["content"]:
                    st.subheader("Content")
                    st.markdown(selected["content"])

                if selected["url"]:
                    st.subheader("URL")
                    st.markdown(selected["url"])

                if selected["error"]:
                    st.subheader("Error")
                    st.error(selected["error"])
        else:
            st.info(f"No submissions with status '{status_filter}'")

finally:
    db.close()
