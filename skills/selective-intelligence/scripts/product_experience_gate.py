"""Check measured product experience evidence. Missing proof does not pass."""
from __future__ import annotations

import json
import math
import sys


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def check(record):
    failures = []
    if not isinstance(record, dict):
        return ["Evidence must be an object"]
    for key in ("surface", "revision", "host", "observed_at"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            failures.append("Missing " + key)
    views = record.get("views", {})
    for mode in ("mobile", "desktop"):
        view = views.get(mode) if isinstance(views, dict) else None
        if not isinstance(view, dict):
            failures.append(f"{mode}: no viewport proof")
            continue
        metrics = ("viewport_width", "viewport_height", "document_width", "document_height")
        if not all(number(view.get(k)) and view[k] > 0 for k in metrics):
            failures.append(f"{mode}: missing or invalid bounds")
        else:
            for axis in ("width", "height"):
                if view[f"document_{axis}"] > view[f"viewport_{axis}"] + 1:
                    failures.append(f"{mode}: default {axis} overflows")
            if mode == "mobile" and view["viewport_width"] >= view["viewport_height"]:
                failures.append("mobile: portrait proof required")
        for key in ("actual_host", "primary_visible", "required_content_not_clipped", "expand_collapse_verified"):
            if view.get(key) is not True:
                failures.append(f"{mode}: {key} not proved")
    # Route owners must declare scope; public content pages are not signup funnels.
    required = record.get("onboarding_required")
    pull_party = record.get("surface") == "pull-party/guest-first-run"
    if type(required) is not bool or (pull_party and required is not True):
        failures.append("Route onboarding scope missing or invalid")
    if required is False and not pull_party:
        return failures
    flow = record.get("onboarding")
    if not isinstance(flow, dict):
        failures.append("No timed onboarding proof")
        return failures
    common = ("value_ms", "signup_visible_ms", "signup_completed_ms", "ready_ms")
    if not all(number(flow.get(k)) and flow[k] >= 0 for k in common):
        failures.append("Missing or invalid navigation-relative milestones")
        return failures
    if list(map(flow.get, common)) != sorted(map(flow.get, common)) or flow.get("value_before_account") is not True:
        failures.append("Value-first milestone order not proved")
    if flow.get("cold_navigation") is not True:
        failures.append("Cold navigation not proved")
    if record.get("surface") == "pull-party/guest-first-run":
        if type(flow.get("actions_before_value")) is not int or flow["actions_before_value"] != 0:
            failures.append("Pull Party reveal was not tap-free")
        if flow.get("first_required_action") != "claim_free_card":
            failures.append("Claim Free Card was not the first required action")
        if flow["signup_visible_ms"] >= 30_000:
            failures.append("Signup did not appear before 30 seconds")
        for key in ("signup_completed_ms", "facebook_claim_ready_ms", "ready_ms"):
            value = flow.get(key)
            if not number(value) or value < flow["signup_completed_ms"] or value >= 60_000:
                failures.append(f"{key} not proved before 60 seconds in order")
    else:
        for milestone, deadline in (("signup_visible_ms", "signup_target_ms"), ("ready_ms", "ready_target_ms")):
            target = flow.get(deadline)
            if not number(target) or target <= 0 or flow[milestone] >= target:
                failures.append(f"{milestone} not proved within a product-defined target")
    return failures


def main():
    record = json.load(sys.stdin)
    failures = check(record)
    print(json.dumps({"passed": not failures, "failures": failures}))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
