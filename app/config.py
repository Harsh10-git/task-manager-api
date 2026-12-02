import os

SECRET_KEY = os.getenv("SECTET_KEY","dev-only-secret-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30