from __future__ import annotations
import hmac

def mask_password(password: str) -> str:
    length = len(password)
    if length == 0:
        return ""
    if length <= 2:
        return "*" * length
    return password[0] + ("*" * (length - 2)) + password[-1]

def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))
def clamp(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    return max(minimum, min(maximum, value))
