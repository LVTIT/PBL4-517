"""Cross-check the redacted #83 evidence offline. No AWS, web or messaging calls."""
import csv
import hashlib
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parent
REV = "bf99eeb4cac296f9b6c41f81016778ba4a1f8d04"
stamp = datetime.fromisoformat


def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def rows(name):
    return [json.loads(line) for line in read(name).splitlines() if line.strip()]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def release():
    record = json.loads(read("release.json"))
    require(record["revision"] == REV and record["previous"].startswith("601c237"), "revision")
    count = sum(record["build"][area]["files"] for area in ("frontend", "backend"))
    active = record["activation"]
    require(count == active["verified_files"] == 74, "release manifest counts")
    require(active["profile"] == "production" and active["demo_flags_enabled"] == 0, "profile")
    require(active["status"] == "active" and not active["prod_migration"] and not active["prod_seed"], "activation")
    require(record["integration"]["tests_pass"] == 40 and record["integration"]["filter_out"] == "rejects SQL injection", "EC2 selection")
    before = read("public.txt")
    after = read("after-cleanup.txt")
    bundle = re.search(r"verified_js_sha256 ([a-f0-9]{64})", before).group(1)
    asset = re.search(r"GET (/\S+\.js) 200", before).group(1)
    for log in (before, after):
        for token in ("GET / 200", "verified_tls TLSv1.3", "backend " + REV + " clean",
                      "GET /api/version 200", "GET /api/health 200", "health ok db connected",
                      "GET /api/products 200", "catalog nonempty", asset + " 200", bundle):
            require(token in log, "public check: " + token)
    for token in ("GET /api/orders 401", "GET /api/admin/orders 401", "POST /api/auth/login 401",
                  "POST /api/auth/logout 403", "CSRF_INVALID", "POST /api/auth/logout 200"):
        require(token in before, token)
    login = json.loads(read("login.json"))
    require(set(login) == {"timestamp", "level", "event", "requestId", "status"}, "unexpected journal fields")
    require(login["status"] == 401 and login["event"] == "auth.login_failed", "A09 event")
    require(str(UUID(login["requestId"])) == login["requestId"] and
            re.findall(r"synthetic_auth_audit (\S+)", before) == [login["requestId"]], "A09 request ID")
    require(record["journal_and_loopback"]["matching_login_events"] == 1, "journal count")
    case = record["catalog_fixture"]
    require(case["results"] == {"O'Brien": 1, "KEVILO": 2, "Absent83": 0} and
            case["review_roundtrip"] and not case["labUnsafeReviewHtml_present"], "catalog")
    print("OK   web release, 74 files reported, HTTPS before/after, CSRF and A09 correlation")
    return asset, bundle, stamp(after.split()[0])


def load_balancer(asset, bundle, after):
    trail = list(csv.DictReader(read("cloudtrail.csv").splitlines()))
    require(len(trail) == len({UUID(r["event_id"]) for r in trail}) == 13, "CloudTrail IDs")
    actions = [(r["event_name"], r["resource_alias"]) for r in trail]
    expected = [("CreateSecurityGroup", "SG"), ("AuthorizeSecurityGroupIngress", "SG"),
                ("RevokeSecurityGroupEgress", "SG"), ("AuthorizeSecurityGroupEgress", "SG"),
                ("CreateTargetGroup", "TG"), ("RegisterTargets", "TG"),
                ("CreateLoadBalancer", "ALB"), ("CreateListener", "ALB"),
                ("ModifyTargetGroup", "TG"), ("ModifyTargetGroup", "TG"),
                ("DeleteLoadBalancer", "ALB"), ("DeleteTargetGroup", "TG"), ("DeleteSecurityGroup", "SG")]
    require(actions == expected, "AWS actions")
    times = [stamp(r["time_ict"]) for r in trail]
    require(times == sorted(times) and times[-1] < after, "cleanup before public check")
    elapsed = times[10] - times[6]
    require(elapsed == timedelta(seconds=807) and times[-1] - times[0] < timedelta(hours=1), "time limit")
    log = read("alb.txt")
    require("private IPv4 count 2" in log and "ALB OK" in log and "bundle sha256 " + bundle in log, "ALB result")
    require(re.findall(r"^(/\S*) 200 \d+$", log, re.M) == ["/api/health", "/api/version", "/", asset], "ALB requests")
    tg = json.loads(read("target.json"))
    require(tg["scheme"] == "internal" and tg["listener"] == "HTTP:80" and tg["target"] == "HTTPS:443" and
            len(set(tg["zones"])) == 2 and tg["target_count"] == 1, "routing")
    obs = tg["observations"]
    require([(o["matcher"], o["status"]) for o in obs] ==
            [(200, "Healthy"), (204, "Unhealthy"), (200, "Healthy")] and "[200]" in obs[1]["detail"], "matcher")
    t0, t1, t2 = (stamp(o["seen_ict"]) for o in obs)
    require(times[6] < t0 < times[8] < t1 < times[9] < t2 < times[10], "observation order")
    require(tg["after"] == {"load_balancers": 0, "target_groups": 0, "security_groups": 3,
                            "temporary_group_present": False}, "console after cleanup")
    print("OK   13 CloudTrail records, 807 s ALB interval, four GETs, matcher 200/204/200, cleanup")


def alerts():
    events = rows("events.jsonl")
    api = rows("telegram.jsonl")
    desktop = rows("desktop.jsonl")
    names = ["INITIAL_SCAN", "NO_CHANGE", "NEW_PORT_DETECTED", "NO_CHANGE", "PORT_CLOSED"]
    require([e["event"] for e in events] == names, "event order")
    require(len({UUID(e["scan_id"]) for e in events}) == 5, "scan IDs")
    for number, event in enumerate(events):
        second = number in (2, 3)
        require(event["slot"] == number and event["ports"] == {"47587": "open", "47545": "open" if second else "closed"}, "socket fixture")
        require(event["baseline"] == ([47545, 47587] if second else [47587]), "baseline")
        require((event["event_id"] is None) == (event["event"] == "NO_CHANGE"), "silent observations")
        if number:
            require(stamp(events[number - 1]["time"]) < stamp(event["time"]), "event time")
    require([m["slot"] for m in api] == [0, 2, 4] and [m["message_id"] for m in api] == [268, 269, 270], "replay")
    require(len(desktop) == len({UUID(m["event_id"]) for m in api}) == 3, "message counts")
    for msg, seen in zip(api, desktop):
        event = events[msg["slot"]]
        require(msg["event_id"] == seen["event_id"] == event["event_id"], "event linkage")
        require(seen["event"] == event["event"] and seen["status"] == "Received", "desktop")
        for part in (seen["summary"], seen["event_id"], seen["event"], "[THỬ NGHIỆM PBL4]"):
            require(part in msg["text"], "replay text")
        when = stamp(msg["utc"])
        require(when > stamp(events[-1]["time"]), "replay must follow fixture")
        local = when + timedelta(hours=7)
        require(seen["displayed_time"] == f"{local.hour - 12}:{local.minute:02d} PM", "display minute")
    print("OK   five local observations, three replayed IDs matched to Telegram Desktop")


def tests():
    ci = read("ci.txt")
    require(re.findall(r"ℹ pass (\d+)", ci) == ["41", "9"] and ci.count("ℹ fail 0") == 2, "CI selection")
    require("UNION" in ci and "stored XSS" in ci and "login audit" in ci, "CI cases")
    audit = json.loads(read("audit.json"))
    require(all(audit[c]["vulnerabilities"]["total"] == 0 for c in ("backend", "frontend")), "npm snapshot")
    local = read("order-test.txt")
    require(REV in local and "# pass 28" in local and "# fail 0" in local and
            "403 with unchanged order and stock" in local and "18 -> 17 -> 18" in local, "database control")
    source = ROOT.parents[2] / "website/backend/tests/api.integration.test.mjs"
    if source.is_file():
        digest = hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if digest not in local:
            print("NOTE current test file differs from recorded test. Use the PR revision for comparison.")
        else:
            print("OK   test source matches recorded LF digest")
    print("OK   recorded CI 41 + 9, npm snapshots, 28 local tests including order-state checks")


if __name__ == "__main__":
    load_balancer(*release())
    alerts()
    tests()
    print("Offline consistency only. No live requests or claims about current service health.")
