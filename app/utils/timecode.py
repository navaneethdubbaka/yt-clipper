from typing import Union

def parse_timecode(value: Union[str, int, float]) -> float:
    if isinstance(value, (int, float)):
        if value < 0:
            raise ValueError("time must be >= 0")
        return float(value)
    s = str(value).strip()
    if s.isdigit():
        return float(int(s))
    parts = s.split(":")
    if len(parts) > 3:
        raise ValueError("Invalid timecode format")
    parts = [p.strip() for p in parts]
    # Support fractional seconds
    parts = [float(p) for p in parts]
    if len(parts) == 1:
        sec = parts[0]
    elif len(parts) == 2:
        sec = parts * 60 + parts[1]
    else:
        sec = parts * 3600 + parts[1] * 60 + parts[2]
    if sec < 0:
        raise ValueError("time must be >= 0")
    return sec

def validate_range(start: float, end: float, max_seconds: float) -> None:
    if start >= end:
        raise ValueError("start must be < end")
    dur = end - start
    if dur <= 0:
        raise ValueError("duration must be > 0")
    if dur > max_seconds:
        raise ValueError(f"duration exceeds max {max_seconds}s")
