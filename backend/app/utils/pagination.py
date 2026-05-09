MAX_PAGE_SIZE = 500
DEFAULT_PAGE_SIZE = 100


def normalize_pagination(skip: int = 0, limit: int = DEFAULT_PAGE_SIZE) -> tuple[int, int]:
    safe_skip = max(skip, 0)
    safe_limit = max(1, min(limit, MAX_PAGE_SIZE))
    return safe_skip, safe_limit
