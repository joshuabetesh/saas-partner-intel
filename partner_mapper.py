"""
partner_mapper.py
SaaS Partner Ecosystem Mapper — Joshua Betesh
Scrapes public partner pages and builds a co-sell overlap map.
Usage: python partner_mapper.py companies.txt
"""

import sys
import json
import time
import urllib.request
from html.parser import HTMLParser
from datetime import datetime


# ── Known ecosystem memberships (manually curated + auto-discovered) ──────────
KNOWN_ECOSYSTEMS = {
    "Crossbeam":    ["Salesforce", "HubSpot", "Slack", "Zoom", "Stripe"],
    "Reveal":       ["Salesforce", "HubSpot", "Pipedrive", "Intercom"],
    "PartnerStack": ["Stripe", "Chargebee", "HubSpot", "Recurly"],
    "AppDirect":    ["AWS", "Google Cloud", "Microsoft", "Salesforce", "Tackle.io"],
    "Tackle":       ["AWS", "Azure", "Google Cloud", "Salesforce"],
    "Impartner":    ["Microsoft", "Salesforce", "HubSpot", "Zendesk"],
}


class TitleParser(HTMLParser):
    """Lightweight HTML parser — extracts the <title> tag."""
    def __init__(self):
        super().__init__()
        self._in_title = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data.strip()


def fetch_title(url: str, timeout: int = 5) -> str:
    """Fetch the <title> of a URL, return empty string on error."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            html = resp.read(8192).decode("utf-8", errors="ignore")
        parser = TitleParser()
        parser.feed(html)
        return parser.title
    except Exception:
        return ""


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
    bonus = 15 if any("Salesforce" in e or "HubSpot" in e for e in overlaps) else 0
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
