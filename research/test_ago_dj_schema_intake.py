import json
import unittest
from pathlib import Path
from datetime import datetime, timezone
from ago_dj_schema_intake import intake

class IntakeTests(unittest.TestCase):
    def test_cases(self):
        root=Path(__file__).resolve().parent.parent/"docs"/"architecture"
        qs,rs=[json.loads((root/f"ago-dj-{kind}-v01.schema.json").read_text()) for kind in ("request","response")]
        q=dict(version="1",requestId="r",scopeRef="scope",profileRef="profile",workloadRef="work",resourceDomain="host",expiresAt="2026-12-22T12:10:00Z",freeRamGiB=12,freeDiskGiB=40,ramFloorGiB=8.5,diskFloorGiB=24)
        a=dict(version="1",requestId="r",provider="p",sourceIdentity="s",observedAt="2026-12-22T12:00:00Z",expiresAt="2026-12-22T12:05:00Z",executionAllowed=False,status="ELIGIBLE_FOR_REVIEW",ramDemandGiB=1,diskDemandGiB=2,ramReserveGiB=.5,diskReserveGiB=1)
        cases=[("valid",{},{},"ELIGIBLE_FOR_REVIEW"),("extra_request",{"extra":1},{},"INVALID_INPUT"),("extra_response",{},{"extra":1},"INVALID_INPUT"),("blank_scope",{"scopeRef":""},{},"INVALID_INPUT"),("bad_timestamp",{},{"observedAt":"yesterday"},"INVALID_INPUT"),("bad_type",{"freeRamGiB":"12"},{},"INVALID_INPUT"),("forged",{},{"executionAllowed":True},"INVALID_INPUT"),("unknown",{},{"ramDemandGiB":None},"REVIEW_ONLY"),("low_ram",{"freeRamGiB":8.52},{},"DEFER"),("wrong_id",{},{"requestId":"x"},"INVALID_INPUT")]
        for key in qs["required"]:
            cases.append(("missing_request_"+key,{key:None},{},"INVALID_INPUT"))
        for key in rs["required"]:
            cases.append(("missing_response_"+key,{}, {key:None},"INVALID_INPUT"))
        for name,qd,ad,expected in cases:
            with self.subTest(name=name):
                req=dict(q,**qd); res=dict(a,**ad)
                if name.startswith("missing_request_"): req.pop(name[len("missing_request_"):])
                if name.startswith("missing_response_"): res.pop(name[len("missing_response_"):])
                self.assertEqual(intake(req,res,qs,rs,now=datetime(2026,12,22,12,1,tzinfo=timezone.utc),max_age_seconds=120,trusted_provider="p",trusted_source="s"),dict(status=expected,executionAllowed=False))
                print(name,"PASS")
if __name__=="__main__": unittest.main()
