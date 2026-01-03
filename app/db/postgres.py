import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

POSTGRES_URI = os.getenv("POSTGRES_URI")

if not POSTGRES_URI:
    raise RuntimeError("POSTGRES_URI not set in environment variables")

conn = psycopg2.connect(
    POSTGRES_URI,
    cursor_factory=RealDictCursor
)

conn.autocommit = True
