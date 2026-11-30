"""Clean synthetic module: credentials come from the environment."""
import os

def database_url():
    return os.environ["DATABASE_URL"]

def api_token():
    return os.environ.get("API_TOKEN", "")

PLACEHOLDER_PASSWORD_LABEL = "example-only"
