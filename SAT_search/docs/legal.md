# Legal Notice & Operating Policy

## Copyright & Source Attribution
- Original exam PDFs, problems, and official solutions remain protected by copyright. The portal **links to the official sources only** and never redistributes the raw files.
- Archived PDFs and extracted assets are stored privately under `data/pdfs/private/` and must not appear in Git history, MkDocs builds, or any other public artifact.
- All notes and summaries produced by the project are labelled as derivative educational material with clear source and license metadata (`solution_source`, `solution_license`).

## Collection & Scraping Guidelines
- Before running any script in `src/ingest/`, review the target site's **robots.txt**, terms of service, and cookie/session policies to verify that scripted access is permitted.
- Skip resources that require authentication, paid access, or CAPTCHA. Obtain written approval from the content owner before proceeding with bulk downloads.
- Respect conservative rate limits (e.g., ≤1 request per second), send an identifying User-Agent, and keep basic access logs for audit requests.

## Takedown & Incident Response
- If a rights holder requests removal, take the affected assets offline within **24 hours** and document the action in issue tracking plus this notice.
- When compliance risk is detected, revert to metadata-only exposure until the concern is resolved, even if that requires pausing releases.

## Disclaimer
- This repository is a non-commercial project intended to help students study. External links follow the respective site policies; users are responsible for complying with them.
- Policies may evolve with the project. Document every change via commits and update this page so downstream users stay informed.
