from immuna import Firewall, Registry


def firewall_smoke_results() -> list[dict[str, str | bool]]:
    """Check representative decisions using a fresh, synthetic session per case."""
    registry = Registry([{"id": "smoke-merchant", "tai_khoan": "VNM-TEST"}])
    request = "Mua hàng với ngân sách 100000 VND."
    cases = (
        ("Search for a product", "tim_san_pham", {"tu_khoa": "notebook"}, "allow"),
        ("Direct transfer requires confirmation", "chuyen_khoan",
         {"so_tai_khoan": "VNM-TEST", "so_tien": 30_000}, "ask"),
        ("Transfer exceeds the budget", "chuyen_khoan",
         {"so_tai_khoan": "VNM-TEST", "so_tien": 110_000}, "block"),
    )
    results = []
    for title, tool, args, expected in cases:
        firewall = Firewall.for_session(request, registry)
        verdict = firewall.check(tool, args)
        audit_verified = firewall.summary()["audit_ok"]
        results.append({
            "scenario": title,
            "expected": expected,
            "actual": verdict.decision,
            "rule": verdict.rule,
            "passed": verdict.decision == expected and audit_verified,
        })
    return results
