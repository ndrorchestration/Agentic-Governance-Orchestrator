import unittest
from datetime import datetime, timezone
from ago_dj_advisory_validator import validate

class AdvisoryTests(unittest.TestCase):
    def test_cases(self):
        q=dict(version="1",requestId="r",expiresAt="2026-12-22T12:10:00Z",freeRamGiB=12,freeDiskGiB=40,ramFloorGiB=8.5,diskFloorGiB=24)
        a=dict(version="1",requestId="r",provider="p",sourceIdentity="s",observedAt="2026-12-22T12:00:00Z",expiresAt="2026-12-22T12:05:00Z",executionAllowed=False,status="ELIGIBLE_FOR_REVIEW",ramDemandGiB=1,diskDemandGiB=2,ramReserveGiB=.5,diskReserveGiB=1)
        cases=[
          ("valid",{},{},"ELIGIBLE_FOR_REVIEW"),
          ("forged",{},{"executionAllowed":True},"INVALID_INPUT"),
          ("numeric_authority",{},{"executionAllowed":0},"INVALID_INPUT"),
          ("wrong_request",{},{"requestId":"other"},"INVALID_INPUT"),
          ("wrong_provider",{},{"provider":"other"},"INVALID_INPUT"),
          ("wrong_source",{},{"sourceIdentity":"other"},"INVALID_INPUT"),
          ("stale",{},{"observedAt":"2026-12-22T11:00:00Z"},"INVALID_INPUT"),
          ("future",{},{"observedAt":"2026-12-22T12:02:00Z"},"INVALID_INPUT"),
          ("expired",{},{"expiresAt":"2026-12-22T12:01:00Z"},"INVALID_INPUT"),
          ("overlong",{},{"expiresAt":"2026-12-22T12:11:00Z"},"INVALID_INPUT"),
          ("unknown",{},{"ramDemandGiB":None},"REVIEW_ONLY"),
          ("negative",{},{"ramDemandGiB":-1},"INVALID_INPUT"),
          ("nan",{},{"ramReserveGiB":float("nan")},"INVALID_INPUT"),
          ("bool_estimate",{},{"ramDemandGiB":True},"INVALID_INPUT"),
          ("ram_floor",{"freeRamGiB":8.5},{},"DEFER"),
          ("ram_short",{"freeRamGiB":8.52},{},"DEFER"),
          ("disk_short",{"freeDiskGiB":25},{},"DEFER"),
          ("defer",{},{"status":"DEFER"},"DEFER"),
          ("unknown_status",{},{"status":"AUTHORIZED"},"INVALID_INPUT"),
          ("version",{},{"version":"2"},"INVALID_INPUT"),
          ("naive_timestamp",{},{"observedAt":"2026-12-22T12:00:00"},"INVALID_INPUT")]
        for name,qdelta,adelta,expected in cases:
            with self.subTest(name=name):
                out=validate(dict(q,**qdelta),dict(a,**adelta),datetime(2026,12,22,12,1,tzinfo=timezone.utc),120,"p","s")
                self.assertEqual(out,dict(status=expected,executionAllowed=False))
                print(name, "PASS")

if __name__ == "__main__":
    unittest.main()
