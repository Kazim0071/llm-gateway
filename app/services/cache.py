import time

CACHE_TTL_SECONDS = 60
_cache = {}

def get_from_cache(prompt: str)-> tuple[str, str] | None:
    
    key = prompt.strip()
    if key not in _cache:
        return None
    
    if time.time() >= _cache[key]["expires_at"]:
        del _cache[key]
        return None
    
    else:
        return _cache[key]["answer"], _cache[key]["model"]

def save_to_cache(prompt: str, answer: str, model: str):
    key = prompt.strip()
    _cache[key] = {
        "prompt": prompt,
        "answer": answer,
        "model": model,
        "expires_at": time.time() + CACHE_TTL_SECONDS
    }