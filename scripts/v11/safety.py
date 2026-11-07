"""Offline candidate gate. Not wired into any legacy launcher."""
import math

def may_submit(*,charged,estimate_with_margin,intent,authorized):
 if not authorized or not intent: return False
 if not all(math.isfinite(v) and v>=0 for v in [charged,estimate_with_margin]):return False
 return charged+estimate_with_margin<=34
