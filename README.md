# SaaS Partner Intel

A Python CLI for partner-led prospecting. Give it a list of target accounts and it checks each one against a curated map of SaaS partner ecosystems (for example co-sell, marketplace, and PRM platforms). It then scores and ranks the accounts by overlap, so outreach can start with the ones that already share partners.

## Usage
    python partner_mapper.py sample_companies.txt

**Input:** a text file with one company per line
**Output:** a ranked table in the terminal plus `partner_intel_YYYYMMDD_HHMMSS.json` (overlaps, 0–100 score, HIGH/MEDIUM/LOW priority)

## How scoring works
Each ecosystem overlap adds 25 points. There's a +15 bonus if an overlapping ecosystem includes Salesforce or HubSpot. The score is capped at 100.

## Note on data
`KNOWN_ECOSYSTEMS` is a small, hand-curated, illustrative sample. Update it with verified partner-directory data before using the output for real prioritization.

Standard library only (Python 3.9+).
