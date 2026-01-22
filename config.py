import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

# Reddit API Configuration
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "RedditMonitor/1.0")
REDDIT_USERNAME = os.getenv("REDDIT_USERNAME")
REDDIT_PASSWORD = os.getenv("REDDIT_PASSWORD")

# MySQL Configuration
MYSQL_UNIX_SOCKET = os.getenv("MYSQL_UNIX_SOCKET")
MYSQL_HOST = os.getenv("MYSQL_HOST")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_USER = os.getenv("MYSQL_USER", "plainbot")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_DATABASE = os.getenv("MYSQL_DB", "lip")

# Build DATABASE_URL - use socket if available, otherwise TCP
if MYSQL_UNIX_SOCKET:
    # Unix socket connection (encode password for special characters)
    DATABASE_URL = (
        f"mysql+pymysql://{MYSQL_USER}:{quote_plus(MYSQL_PASSWORD)}"
        f"@localhost/{MYSQL_DATABASE}?unix_socket={MYSQL_UNIX_SOCKET}"
    )
else:
    # TCP connection
    DATABASE_URL = (
        f"mysql+pymysql://{MYSQL_USER}:{quote_plus(MYSQL_PASSWORD)}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )

# Monitored Subreddits
SUBREDDITS = ["LocalLLaMA", "LangChain"]
