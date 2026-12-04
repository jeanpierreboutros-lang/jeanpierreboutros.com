# Production website checks

KnownHost traced the 4 December 2026 home-connection block to a burst of requests
from an automated SEO audit. Preserve the site's firewall and other protections.

- Run local build/content/schema checks first. Reuse unchanged delivery evidence.
- For production requests, use one active audit process and one URL fetch at a
  time. Never fan out requests through thread pools or parallel audit scripts.
- Prefer a few affected URLs over a complete page, responsive-image, bot-agent,
  or redirect matrix. Do not fetch every image size for routine maintenance.
- Use the shared `audit_requests.py` runner for live audit batches. Its default
  is a 3-second pause after each completed fetch, a 25-fetch budget, and an
  immediate stop after transport failure or HTTP 403/429/503. Redirects may add
  HTTP transactions within one fetch. Provider-confirmed stricter limits win.
- The spacing is a conservative local safeguard, not a documented KnownHost
  threshold or a guarantee against another block. Obtain concrete guidance
  from the provider before considering a faster rate.
- Inspect `complete` and `stop_reason` in audit output. Exit 2 means coverage was
  incomplete; never describe budget-limited or interrupted results as a full pass.
- Keep account, home-IP, support-ticket and raw network evidence local. The
  private handoff is `docs/SEARCH-FOLLOWUP-PRIVATE-2026-12-04.md`; do not stage it
  or the local read-only SEO recheck/evidence in a public commit.
