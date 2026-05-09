from fastapi import HTTPException, status


BBox = tuple[float, float, float, float]


def parse_bbox(bbox: str | None) -> BBox | None:
    if not bbox:
        return None

    parts = [p.strip() for p in bbox.split(",")]
    if len(parts) != 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid bbox format. Expected: minx,miny,maxx,maxy",
        )

    try:
        minx, miny, maxx, maxy = map(float, parts)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid bbox values. Coordinates must be numeric",
        ) from exc

    if minx >= maxx or miny >= maxy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid bbox bounds. Expected minx < maxx and miny < maxy",
        )

    return minx, miny, maxx, maxy
