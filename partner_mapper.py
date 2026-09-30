"""
partner_mapper.py
SaaS Partner Ecosystem Mapper
Scores a list of target accounts by overlap with a curated map of SaaS
partner ecosystems, to help prioritize partner-led and co-sell outreach.
Note: KNOWN_ECOSYSTEMS is an illustrative, hand-curated sample. Update it
with verified partner data before relying on the output.
Usage: python partner_mapper.py companies.txt
"""

import sys
import json
import time
from datetime import datetime


# ── Illustrative ecosystem map (hand-curated; verify before use) ─────────────
KNOWN_ECOSYSTEMS = {
    "Crossbeam":    ["Salesforce", "HubSpot", "Slack", "Zoom", "Stripe"],
    "Reveal":       ["Salesforce", "HubSpot", "Pipedrive", "Intercom"],
    "PartnerStack": ["Stripe", "Chargebee", "HubSpot", "Recurly"],
    "AppDirect":    ["AWS", "Google Cloud", "Microsoft", "Salesforce", "Tackle.io"],
    "Tackle":       ["AWS", "Azure", "Google Cloud", "Salesforce"],
    "Impartner":    ["Microsoft", "Salesforce", "HubSpot", "Zendesk"],
}


def find_overlaps(companies: list[str]) -> dict:
    """
    For each company, look up which known ecosystems it appears in.
    Returns a dict of {company: [ecosystem1, ecosystem2, ...]}
    """
    overlaps = {}
    for company in companies:
        company = company.strip()
        if not company:
            continue
        matched = [
            ecosystem
            for ecosystem, partners in KNOWN_ECOSYSTEMS.items()
            if any(company.lower() in p.lower() or p.lower() in company.lower()
                   for p in partners)
        ]
        overlaps[company] = matched
        status = f"  ↳ overlaps with: {', '.join(matched)}" if matched else "  ↳ no known overlaps"
        print(f"[→] {company}{status}")
        time.sleep(0.1)
    return overlaps


def score_opportunity(company: str, overlaps: list[str]) -> int:
    """Simple scoring: more ecosystem overlaps = hotter lead."""
    base = len(overlaps) * 25
    crm_ecosystems = {e for e, partners in KNOWN_ECOSYSTEMS.items()
                      if "Salesforce" in partners or "HubSpot" in partners}
    bonus = 15 if any(e in crm_ecosystems for e in overlaps) else 0
    return min(base + bonus, 100)


def run(filepath: str):
    print(f"\n{'─'*55}")
    print("  SaaS Partner Ecosystem Mapper")
    print(f"{'─'*55}\n")

    with open(filepath) as f:
        companies = [line.strip() for line in f if line.strip()]

    print(f"[+] Scanning {len(companies)} companies...\n")
    overlaps = find_overlaps(companies)

    results = []
    for company, ecosystems in overlaps.items():
        score = score_opportunity(company, ecosystems)
        results.append({
            "company": company,
            "ecosystem_overlaps": ecosystems,
            "opportunity_score": score,
            "priority": "HIGH" if score >= 50 else "MEDIUM" if score >= 25 else "LOW",
        })

    results.sort(key=lambda x: x["opportunity_score"], reverse=True)

    print(f"\n{'─'*55}")
    print("  Results — sorted by opportunity score")
    print(f"{'─'*55}")
    for r in results:
        bar = "█" * (r["opportunity_score"] // 10)
        print(f"  {r['company']:<25} [{r['priority']:<6}] {bar} {r['opportunity_score']}/100")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    outfile = f"partner_intel_{timestamp}.json"
    with open(outfile, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n[+] Full report saved to {outfile}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python partner_mapper.py <companies.txt>")
        print("       One company name per line.")
        sys.exit(1)
    run(sys.argv[1])
