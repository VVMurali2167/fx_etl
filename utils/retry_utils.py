import time
import functools
import requests
from config import MAX_RETRIES

def retry(exceptions=(requests.exceptions.RequestException,), tries=None, delay=2):
    """
    Retry decorator for API/network calls.
    Max retries configurable via environment variable MAX_RETRIES.
    """
    if tries is None:
        tries = MAX_RETRIES

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while attempt < tries:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    attempt += 1
                    if attempt == tries:
                        raise
                    print(f"Retry {attempt}/{tries} after error: {e}. Waiting {delay}s...")
                    time.sleep(delay)
        return wrapper
    return decorator
