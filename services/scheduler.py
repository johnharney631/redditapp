"""
Background scheduler for periodic data fetching.
This can be run separately or integrated with Streamlit's session state.
"""
import threading
import time
from datetime import datetime
from db.database import SessionLocal
from reddit.monitor import RedditMonitor
from config import SUBREDDITS


class BackgroundFetcher:
    """Periodically fetch data from Reddit in the background."""

    def __init__(self, interval_seconds: int = 300):
        self.interval = interval_seconds
        self.monitor = RedditMonitor(SUBREDDITS)
        self._running = False
        self._thread = None
        self.last_fetch = None

    def _fetch_loop(self):
        """Main fetch loop running in background thread."""
        while self._running:
            try:
                db = SessionLocal()
                self.monitor.fetch_posts(db, sort="new", limit=25)
                self.last_fetch = datetime.utcnow()
                db.close()
            except Exception as e:
                print(f"Background fetch error: {e}")

            time.sleep(self.interval)

    def start(self):
        """Start the background fetcher."""
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._fetch_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the background fetcher."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
