import re
def safe_int(value, default=20, minimum=1, maximum=100):
    try: return max(minimum, min(maximum, int(value)))
    except (TypeError, ValueError): return default
def clean_query(value, maximum=100):
    return re.sub(r"\s+", " ", (value or "").strip())[:maximum]


def is_valid_search_query(value):
    query = clean_query(value)
    return bool(query) and bool(re.fullmatch(r"[\w\s-]+", query, flags=re.UNICODE))
