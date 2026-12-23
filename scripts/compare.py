#!/usr/bin/env python3
"""Rank food app bills. Reads JSON on stdin, prints a markdown table."""
import json
import math
import sys

AMOUNTS = ("item_total", "delivery", "taxes_and_charges", "discount", "to_pay")


def check(data):
    quotes = data.get("quotes") if isinstance(data, dict) else None
    if not isinstance(quotes, list) or not quotes:
        raise ValueError("'quotes' must be a non-empty list")
    for q in quotes:
        if not isinstance(q, dict) or not q.get("app"):
            raise ValueError("every quote needs an 'app'")
        for key in AMOUNTS:
            v = q.get(key)
            if v is None:
                continue
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
                raise ValueError(f"{q['app']}: '{key}' must be a number >= 0 or null, got {v!r}")
    return quotes


def money(v):
    return "not shown" if v is None else f"₹{v:,.2f}".removesuffix(".00")


def cell(v):
    return str(v).replace("|", "/").replace("\n", " ") if v else "-"


def portion(q):
    return " ".join(str(q.get("portion") or "").lower().split())


def render(data):
    quotes = check(data)
    # Python's sort is stable, so ties keep input order.
    ranked = sorted(quotes, key=lambda q: (q.get("to_pay") is None, q.get("to_pay") or 0))
    out = [
        f"**{cell(data.get('dish'))}** from **{cell(data.get('restaurant'))}** x {data.get('quantity', 1)}",
        "",
        "| App | Portion | Item | Delivery | Tax and charges | Discount | Coupon | Final bill | ETA |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for q in ranked:
        app = cell(q["app"]) + (" (typed in)" if q.get("source") == "manual" else "")
        amounts = [money(q.get(k)) for k in AMOUNTS[:4]]
        out.append("| " + " | ".join(
            [app, cell(q.get("portion")), *amounts, cell(q.get("coupon")),
             f"**{money(q.get('to_pay'))}**", cell(q.get("eta"))]) + " |")
    out.append("")

    billed = [q for q in ranked if q.get("to_pay") is not None]
    missing = [q["app"] for q in ranked if q.get("to_pay") is None]
    portions = {portion(q) for q in billed}
    if len(billed) < 2:
        out.append("No winner: need a final bill from at least 2 apps.")
    elif len(portions) > 1 or "" in portions:
        out.append("No winner: portions differ or are not known.")
    else:
        best = billed[0]["to_pay"]
        winners = [q["app"] for q in billed if q["to_pay"] == best]
        if len(winners) == len(billed):
            out.append(f"Same price on {', '.join(winners)}: {money(best)}.")
        else:
            gap = billed[len(winners)]["to_pay"] - best
            out.append(f"Cheapest: {', '.join(winners)} at {money(best)}. Saves {money(gap)} over the next app.")
    if missing:
        out.append(f"Final bill not available: {', '.join(missing)}.")
    return "\n".join(out)


if __name__ == "__main__":
    try:
        print(render(json.load(sys.stdin)))
    except ValueError as e:  # includes bad JSON
        sys.exit(f"error: {e}")
