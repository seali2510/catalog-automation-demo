"""Run a fictional catalog batch against an in-memory ERP."""
import argparse
import json
from dataclasses import asdict, dataclass, replace


@dataclass(frozen=True)
class Product:
    name: str
    category: str


class SimulatedERP:
    def __init__(self, ignore_category_for=None):
        self._products = {
            "DEMO-101": Product("Citrus Seltzer", "Uncategorized"),
            "DEMO-102": Product("Ginger Soda", "Uncategorized"),
        }
        self._ignore_category_for = ignore_category_for

    def read(self, sku):
        return self._products[sku]

    def save(self, sku, product):
        if sku == self._ignore_category_for:
            product = replace(product, category=self.read(sku).category)
        self._products[sku] = product
        return "accepted"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approve", action="store_true", help="Approve the displayed batch")
    parser.add_argument("--simulate-mismatch", action="store_true", help="Silently ignore one category change")
    parser.add_argument("--rollback", action="store_true", help="Restore and verify both records after applying")
    args = parser.parse_args()
    if args.rollback and not args.approve:
        parser.error("--rollback requires --approve")

    erp = SimulatedERP(ignore_category_for="DEMO-102" if args.simulate_mismatch else None)
    proposed = {
        "DEMO-101": Product("Lime Seltzer", "Sparkling Water"),
        "DEMO-102": Product("Ginger Craft Soda", "Soft Drinks"),
    }
    before = {sku: erp.read(sku) for sku in proposed}

    def audit(event, **details):
        print(json.dumps({"batch": "demo-001", "event": event, **details}))

    for sku, expected in proposed.items():
        audit("proposed", sku=sku, before=asdict(before[sku]), expected=asdict(expected))
    if not args.approve:
        audit("approval_required", writes=0)
        return 0

    audit("approved", records=len(proposed))
    mismatches = 0
    for sku, expected in proposed.items():
        response = erp.save(sku, expected)
        observed = erp.read(sku)
        verified = observed == expected
        mismatches += int(not verified)
        audit("verified" if verified else "mismatch", sku=sku, save_response=response,
              expected=asdict(expected), observed=asdict(observed))

    if args.rollback:
        failures = 0
        for sku, original in before.items():
            response = erp.save(sku, original)
            observed = erp.read(sku)
            restored = observed == original
            failures += int(not restored)
            audit("restored" if restored else "restore_mismatch", sku=sku,
                  save_response=response, expected=asdict(original), observed=asdict(observed))
        audit("rollback_complete", failures=failures)
        if failures:
            return 2

    audit("batch_complete", verification_mismatches=mismatches)
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
