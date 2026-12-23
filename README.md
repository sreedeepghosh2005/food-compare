# food-compare

A Claude skill that compares the final bill for one dish across Zomato, Swiggy and other food delivery apps.

It compares the amount you pay, not the menu price. That includes delivery, tax, fees and coupons.

> **Status:** early version. The ranking script has tests. The full flow has not been tested with live Swiggy and Zomato accounts yet.

## Example

This table uses made-up prices.

| App | Portion | Item | Delivery | Tax and charges | Discount | Coupon | Final bill | ETA |
|---|---|---|---|---|---|---|---|---|
| Swiggy | full | ₹320 | ₹35 | ₹28 | ₹60 | CODE | **₹323** | 30-35 min |
| Zomato | full | ₹330 | not shown | not shown | not shown | - | **₹341.50** | - |

Cheapest: Swiggy at ₹323. Saves ₹18.50 over the next app.

## Install

You need [Claude Code](https://claude.com/claude-code) and Python 3.9 or newer. There are no Python packages to install.

```bash
git clone https://github.com/sreedeepghosh2005/food-compare.git ~/.claude/skills/food-compare
```

Then connect your own accounts:

1. Open claude.ai, then Settings > Connectors > Add custom connector.
2. Add Swiggy: `https://mcp.swiggy.com/food`
3. Add Zomato: `https://mcp-server.zomato.com/mcp`
4. Sign in to both.
5. Save the same delivery address in both apps.
6. Restart Claude Code.

## Use

```
/food-compare chicken biryani from <restaurant>, <area>
```

For an app with no connector, such as Toing or Ownly, tell Claude the final bill you see in the app. It adds it to the table.

## How it works

1. Claude finds the same restaurant, outlet, dish and portion in each app.
2. It puts the dish in each cart to read the final bill.
3. It tries coupons and keeps the lowest bill.
4. `scripts/compare.py` ranks the bills. It names no winner if portions differ or a bill is missing.

## Limits

- **It uses your cart.** The skill tells Claude to ask before it replaces items already there.
- **It is told never to place an order.** This is an instruction to Claude, not a technical block. Check any tool permission prompt before you accept it.
- Swiggy returns only coupons that work with cash on delivery. Bank and UPI offers do not show.
- Zomato may not show the final bill before checkout. The table then says "not shown".
- Prices and offers depend on your account, address and time.

## Tests

```bash
cd scripts && python3 test_compare.py
```

## Terms

This is an unofficial project for personal use. It is not linked to or approved by Zomato, Swiggy or any other app. Names belong to their owners.

It contains no app code, keys or scrapers. It works only through connectors you add to Claude yourself. Zomato says it does [not allow third-party apps on its MCP server](https://github.com/Zomato/mcp-server-manifest) right now. Read each app's terms before you use this, and ask them before you build a product on it.

## License

MIT
