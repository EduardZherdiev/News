import re
def safe_int(value, default=20, minimum=1, maximum=100):
    try: return max(minimum, min(maximum, int(value)))
    except (TypeError, ValueError): return default
def clean_query(value, maximum=100): return re.sub(r"\s+", " ", (value or "").strip())[:maximum]
