#!/usr/bin/env python3
"""
Europe 16-Country VAT & 25-Country EPR Compliance Lookup CLI
Maintained by Boran Consulting (https://www.szboran.cn/)
"""
import argparse
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_data():
    vat = json.loads((DATA_DIR / "vat-16-countries.json").read_text(encoding="utf-8"))
    epr = json.loads((DATA_DIR / "epr-25-countries.json").read_text(encoding="utf-8"))
    return vat, epr


def main():
    parser = argparse.ArgumentParser(
        description="Look up European VAT (16 countries) and EPR (25 countries) reference rules."
    )
    parser.add_argument("country", nargs="?", help="2-letter country code (e.g. de, fr, pl, uk, es, it).")
    parser.add_argument("--list-vat", action="store_true", help="List all 16 VAT countries.")
    parser.add_argument("--list-epr", action="store_true", help="List all 25 EPR countries.")
    parser.add_argument("--json", action="store_true", help="Output result as JSON.")
    args = parser.parse_args()

    vat_data, epr_data = load_data()

    if args.list_vat:
        items = vat_data["countries"]
        if args.json:
            print(json.dumps(items, ensure_ascii=False, indent=2))
            return
        for c in items:
            print(f"{c['code'].upper():<4} {c['name_en']:<20} Rate: {c['standard_rate']:<6} Time: {c['reference_lead_time']}")
        print(f"\nNote: {vat_data['note']}")
        return

    if args.list_epr:
        items = epr_data["countries"]
        if args.json:
            print(json.dumps(items, ensure_ascii=False, indent=2))
            return
        for c in items:
            print(f"{c['country_cc']:<4} {c['name_zh']:<8} [{c['tier']}] {c['url_en']}")
        return

    if not args.country:
        parser.print_help()
        return

    code = args.country.strip().lower()
    vat_hit = next((c for c in vat_data["countries"] if c["code"].lower() == code), None)
    epr_hit = next((c for c in epr_data["countries"] if c["code"].lower() == code or c["country_cc"].lower() == code), None)

    out = {"country": code.upper(), "vat": vat_hit, "epr": epr_hit, "disclaimer": vat_data["note"]}
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    if not vat_hit and not epr_hit:
        print(f"No entry found for '{code}'. Try --list-vat or --list-epr.")
        return

    print(f"=== {code.upper()} Compliance Snapshot ===")
    if vat_hit:
        print(f"[VAT] {vat_hit['name_en']} ({vat_hit['name_zh']})")
        print(f"  Standard Rate : {vat_hit['standard_rate']}")
        print(f"  Lead Time     : {vat_hit['reference_lead_time']} (subject to official authority review)")
        print(f"  Filing Cycle  : {vat_hit['filing_cycle']}")
        print(f"  EORI          : {vat_hit['eori']}")
        print(f"  Guide         : {vat_hit['url_en']}")
    if epr_hit:
        print(f"[EPR] {epr_hit['name_zh']} ({epr_hit['tier']})")
        print(f"  Categories    : {epr_hit['categories']}")
        print(f"  Guide         : {epr_hit['url_en']}")


if __name__ == "__main__":
    main()
