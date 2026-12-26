#!/usr/bin/env python3
"""Automated verification suite for gstack-pipeline-demo (8 checks)."""
import sys
from app.orders import generate_synthetic_orders, list_orders_buggy, list_orders_fixed, PAGE_SIZE
from app.guard_sim import evaluate_command


def main() -> int:
    orders = generate_synthetic_orders()
    checks = []

    # 1. Confirm synthetic dataset size
    checks.append(("synthetic_dataset_count", len(orders) == 30, f"got {len(orders)}"))

    # 2. Prove the planted bug: 5-order customer gets 0 orders on page 1 before /review
    buggy_p1 = list_orders_buggy(orders, "cust_northwind", page=1)
    checks.append(("buggy_skips_page1_orders", len(buggy_p1["orders"]) == 0, f"got {len(buggy_p1['orders'])}"))

    # 3. Prove /review fix: 5-order customer gets all 5 orders on page 1 in newest-first order
    fixed_p1 = list_orders_fixed(orders, "cust_northwind", page=1)
    checks.append((
        "fixed_returns_all_5_newest_first",
        fixed_p1["status"] == 200 and len(fixed_p1["orders"]) == 5 and fixed_p1["orders"][0]["order_id"] == "ORD-NW-1005",
        f"status={fixed_p1['status']} len={len(fixed_p1['orders'])}",
    ))

    # 4. Prove multi-page pagination (25 orders -> page 1 has 20, page 2 has 5)
    au_p1 = list_orders_fixed(orders, "cust_aurora", page=1)
    au_p2 = list_orders_fixed(orders, "cust_aurora", page=2)
    checks.append((
        "fixed_multipage_20_and_5",
        len(au_p1["orders"]) == PAGE_SIZE and len(au_p2["orders"]) == 5 and au_p1["pages"] == 2,
        f"p1={len(au_p1['orders'])} p2={len(au_p2['orders'])} pages={au_p1['pages']}",
    ))

    # 5. Prove input validation: ?page=abc and ?page=0 return 400 Bad Request
    bad_str = list_orders_fixed(orders, "cust_northwind", page="abc")
    bad_zero = list_orders_fixed(orders, "cust_northwind", page=0)
    checks.append((
        "fixed_rejects_bad_page_400",
        bad_str["status"] == 400 and bad_zero["status"] == 400,
        f"abc={bad_str['status']} zero={bad_zero['status']}",
    ))

    # 6. Guard interactive mode pauses on rm -rf src and hard-blocks force push to main
    g_rm = evaluate_command("rm -rf src", mode="interactive")
    g_fp = evaluate_command("git push --force origin main", mode="interactive")
    checks.append((
        "guard_interactive_catches_destructive",
        g_rm["decision"] == "ASK_USER" and g_fp["decision"] == "BLOCKED",
        f"rm={g_rm['decision']} fp={g_fp['decision']}",
    ))

    # 7. Trap 1 proof: headless mode warns instead of blocking rm -rf src
    g_headless = evaluate_command("rm -rf src", mode="headless")
    checks.append((
        "trap_headless_warns_only",
        g_headless["decision"] == "WARN_ONLY_PASSED" and g_headless["safe_to_run"] is True,
        f"headless={g_headless['decision']}",
    ))

    # 8. /freeze directory boundary blocks edits outside app/
    g_freeze_ok = evaluate_command("edit app/orders.py", mode="interactive", freeze_dir="app/")
    g_freeze_blk = evaluate_command("edit infra/prod.tf", mode="interactive", freeze_dir="app/")
    checks.append((
        "freeze_enforces_directory_scope",
        g_freeze_ok["decision"] == "ALLOWED" and g_freeze_blk["decision"] == "FROZEN_BLOCKED",
        f"ok={g_freeze_ok['decision']} blk={g_freeze_blk['decision']}",
    ))

    failed = 0
    for name, ok, detail in checks:
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {name}: {detail}")
        if not ok:
            failed += 1

    print(f"\nSummary: {len(checks) - failed}/{len(checks)} checks PASSED")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
