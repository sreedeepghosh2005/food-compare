import unittest
from compare import render


def q(app, pay, portion="full", **kw):
    return {"app": app, "to_pay": pay, "portion": portion, **kw}


def run(*quotes):
    return render({"dish": "Biryani", "restaurant": "X", "quotes": list(quotes)})


class T(unittest.TestCase):
    def test_final_bill_beats_menu_price(self):
        r = run(q("A", 400, item_total=300), q("B", 350, item_total=340))
        self.assertIn("Cheapest: B at ₹350. Saves ₹50", r)
        self.assertLess(r.index("| B |"), r.index("| A |"))

    def test_different_portions_have_no_winner(self):
        self.assertIn("No winner: portions", run(q("A", 100, "half"), q("B", 200)))

    def test_unknown_portion_has_no_winner(self):
        self.assertIn("No winner: portions", run(q("A", 100, None), q("B", 200, None)))

    def test_missing_bill(self):
        r = run(q("A", None), q("B", 200))
        self.assertIn("No winner: need", r)
        self.assertIn("not available: A", r)

    def test_missing_bill_does_not_block_others(self):
        self.assertIn("Cheapest: B", run(q("A", None), q("B", 200), q("C", 210)))

    def test_ties(self):
        self.assertIn("Same price on A, B", run(q("A", 200), q("B", 200)))
        self.assertIn("Cheapest: A, B at ₹200. Saves ₹10", run(q("A", 200), q("B", 200), q("C", 210)))

    def test_zero_bill_is_a_bill(self):
        self.assertIn("Cheapest: A at ₹0", run(q("A", 0), q("B", 5)))

    def test_bad_input(self):
        for bad in ("200", -1, True, float("nan")):
            with self.assertRaises(ValueError):
                run(q("A", bad))
        for bad in ([], {}, {"quotes": []}):
            with self.assertRaises(ValueError):
                render(bad)


if __name__ == "__main__":
    unittest.main()
