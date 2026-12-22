"""Isolated research validator. Never grants execution authority."""
import math
from datetime import datetime

def validate(request, response, now, max_age_seconds, trusted_provider, trusted_source):
    def result(status):
        return {"status": status, "executionAllowed": False}
    def stamp(value):
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if t.tzinfo is None:
            raise ValueError("timezone required")
        return t
    def number(value):
        return type(value) in (int, float) and math.isfinite(value) and value >= 0
    try:
        if request["version"] != "1" or response["version"] != "1":
            return result("INVALID_INPUT")
        if response["executionAllowed"] is not False:
            return result("INVALID_INPUT")
        if not request["requestId"] or response["requestId"] != request["requestId"]:
            return result("INVALID_INPUT")
        if response["provider"] != trusted_provider or response["sourceIdentity"] != trusted_source:
            return result("INVALID_INPUT")
        observed, expires, deadline = map(stamp, (response["observedAt"], response["expiresAt"], request["expiresAt"]))
        if not number(max_age_seconds) or not observed <= now < expires <= deadline or (now-observed).total_seconds() > max_age_seconds:
            return result("INVALID_INPUT")
        available = [request[k] for k in ("freeRamGiB", "freeDiskGiB", "ramFloorGiB", "diskFloorGiB")]
        estimates = [response[k] for k in ("ramDemandGiB", "diskDemandGiB", "ramReserveGiB", "diskReserveGiB")]
        if not all(map(number, available)) or not all(v is None or number(v) for v in estimates):
            return result("INVALID_INPUT")
        status = response["status"]
        if status not in ("DEFER", "REVIEW_ONLY", "REASSESS", "INVALID_INPUT", "ELIGIBLE_FOR_REVIEW"):
            return result("INVALID_INPUT")
        if status != "ELIGIBLE_FOR_REVIEW":
            return result(status)
        ram, disk, rf, df = available
        if ram <= rf or disk <= df:
            return result("DEFER")
        if any(v is None for v in estimates):
            return result("REVIEW_ONLY")
        rd, dd, rr, dr = estimates
        if ram-rf < rd+rr or disk-df < dd+dr:
            return result("DEFER")
        return result("ELIGIBLE_FOR_REVIEW")
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError):
        return result("INVALID_INPUT")
