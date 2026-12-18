"""Optional private PostgreSQL store. Never send database credentials to clients."""
from contextlib import contextmanager
import os
from urllib.parse import parse_qs, urlsplit
from functools import lru_cache

def enabled():
    return bool(os.getenv("KRISHIMITRA_DATABASE_URL"))

def connect():
    import psycopg
    uri = os.environ["KRISHIMITRA_DATABASE_URL"]
    mode = parse_qs(urlsplit(uri).query).get("sslmode", ["require"])[0]
    return psycopg.connect(uri, sslmode=mode if mode in ("verify-full","verify-ca") else "require",
                           connect_timeout=8, prepare_threshold=None)

@lru_cache(maxsize=1)
def prepare():
    with connect() as db:
        db.execute("SELECT id, salt, digest, farm FROM krishi_private.farmers LIMIT 0")
        db.execute("SELECT day, owner, feature, used FROM krishi_private.usage LIMIT 0")

@contextmanager
def transaction():
    prepare()
    with connect() as db:
        yield db
