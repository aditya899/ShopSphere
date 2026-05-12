# backend/src/services/token_counter.py (new file)
from langchain_community.callbacks import get_openai_callback  # Or Groq equivalent
import logging

logger = logging.getLogger(__name__)

def track_tokens(func):
    def wrapper(*args, **kwargs):
        # Count tokens before/after
        with get_openai_callback() as cb:
            result = func(*args, **kwargs)
        logger.info(f"Tokens used: {cb.total_tokens}")
        return result
    return wrapper

@track_tokens
def invoke_agent(query):
    pass