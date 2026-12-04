# Search maintenance — 4 December 2026

## Published correction

KnownHost cPanel reports content commit `7b6f8b43f403a53af799efc97373137c0f2f6731` deployed on **4 December 2026 at 11:53:49 AM, Asia/Beirut**. Documentation-only commits after it do not imply another runtime deployment.

The project `/projects/studio-integration/` now has the distinct title **Merwas & Playsound Studio Integration | Jean-Pierre Boutros**. The service `/studio-system-integration/` retains **Studio Audio System Integration | Jean-Pierre Boutros**. The project review date and sitemap lastmod are 4 December; production dates remain unchanged. The checker now requires one unique title for every canonical page rather than accepting 59 unique titles for 60 pages.

The newer **29 November** redirect correction, `10e1c5076ebd3f0df012bd463910212e0c273f93`, was fetched and retained before the patch. Do not restore the older HostGator-era fragment over the current KnownHost rules.

## Current inventory

| Content | Count |
| --- | ---: |
| Canonical HTML pages / sitemap URLs | 60 |
| Homepage / services / projects / directories / software | 1 / 6 / 48 / 4 / 1 |
| FOH / monitors / broadcast / studio / technical filters | 29 / 13 / 1 / 3 / 2 |
| Featured projects | 6 |
| Collaboration names / gallery photographs | 43 / 40 |
| Studio release entries / artist groups | 51 / 27 |

Mixed FOH/monitor assignments are displayed accurately but belong to the FOH filter, so these filter counts are mutually exclusive. The selected one-page profile remains the PDF published in `26b0c81`: 21 links, including 17 dedicated project links. See [Nancy concert and profile release](NANCY-CONCERTS-2026-11-27.md).

## Validation and limits

- The stricter uniqueness assertion first reproduced the duplicate-title failure. After the source correction, production generation and the site checker passed for all 60 pages, including **7,506** property/domain/range checks against the freshly downloaded official Schema.org vocabulary. JavaScript/shell syntax and whitespace checks passed.
- The initial audit fetched all 60 canonical pages successfully and matched their bytes to the pre-patch checkout. This is an initial HTML inventory check, not a complete resource audit of the subsequent patch.
- After deployment, Google's **11:59 AM** live inspection of the changed project reported **URL is available to Google / Page can be indexed**, with one valid breadcrumb. Its tested HTML contains the exact new title and the 4 December review date. The project also appeared indexed in its separate index inspection; the live test does not prove Google has replaced the indexed title.
- Fresh homepage PageSpeed reports before this metadata-only deployment measured **97–98 mobile / 100 desktop** performance, other scored categories **100**, Agentic Browsing **3/3**. No real-user Core Web Vitals data was available. [Initial report](https://pagespeed.web.dev/analysis/https-www-jeanpierreboutros-com/j9e0uy5ilaq4dzm85dd4np?form_factor=mobile); [repeat report](https://pagespeed.web.dev/analysis/https-www-jeanpierreboutros-com/0tytao9qw2pvxbg588qq1g?form_factor=mobile).
- Later direct origin connections from the audit network timed out, including a focused post-patch request. Google independently fetched the updated project successfully. No fresh complete asset, redirect-matrix or verified crawler-IP pass is claimed.

## Search follow-up

Both primary search sitemaps were successfully processed with **60 URLs** when checked on 4 December. All 12 projects in Google's older pending-indexing report were inspected individually. Four selected indexing requests received an accepted priority-queue confirmation; queue acceptance is not indexing. The later individual results differed from the older aggregate report. Account observations and query/country details are retained in local audit evidence, outside this public release record. No new GA4 receipt or booking measurement was collected.

Monitor actual inclusion after normal report updates. Do not repeatedly resubmit the same requests or equate an all-known-URL count with the fraction of current sitemap pages indexed. Current public content, linked identity and crawler permissions remain in place; there is no universal AI-search score or citation guarantee.

## StudioJPB migration and hosting follow-up

Public recursive DNS on 4 December returned **cp1.privatesystems.net through cp4.privatesystems.net** for `studiojpb.com`. With the owner's explicit confirmation, Google's actual ownership TXT was added as a separate apex record in KnownHost cPanel. The first Google attempt preceded propagation and failed; after the token appeared in public recursive DNS and the cp1 authoritative response, the retry succeeded. Google displayed **Ownership verified**, and Settings confirmed **You are a verified owner**. Retain that TXT record. Existing SPF, DKIM, DMARC, MX, A/AAAA and mail services were preserved.

Google's Change of Address check from `studiojpb.com` to `jeanpierreboutros.com` passed **Verification for both sites** but failed the required homepage redirect check with **Couldn’t fetch the page — http://studiojpb.com/**. The interface explicitly said the request could not proceed. **No Change of Address was filed.** The newly verified old property's reports were still processing, so historical performance/links exports were unavailable.

Resolve that fetch failure before retrying. The current verification/DNS route is KnownHost, not the historical HostGator zone. Once available, review old landing-page/link exports and run focused legacy-URL, query and redirect checks. The www source variant also needs its own verified property and migration review under [Google's current instructions](https://support.google.com/webmasters/answer/9370220?hl=en). Do not extrapolate November's matrix to today's routing.

The account-level IP Blocker is empty; cPanel reports no recent web-server or suEXEC errors. Imunify360's available account interface did not expose firewall incidents, and Resource Usage had no period data. These observations do not rule out a provider firewall or routing problem. A support request is prepared locally and remains **unsent**. No security control or existing mail/routing record was changed; the approved ownership TXT is the only DNS addition.

Retain the earlier unrelated email-migration follow-up in [the KnownHost handoff](RELEASE-2026-11-27.md); this session did not verify post-cutover mailbox sync or authorize a support reply.

## Credit requests

The [credit-request drafts](OUTREACH-DRAFTS.md) now include RY X requests for Qatar Philharmonic and Doha Film Institute, using official contacts checked on 4 December. An AUB draft has no confirmed recipient yet. All requests remain **unsent**, including the older three drafts. No testimonial was invented or published.

## Next session

1. Restore Google's access to the old HTTP homepage, then rerun Change of Address validation. Ownership is complete; the migration filing remains blocked by the fetch check. Review old URL/link reports when processing completes.
2. Resolve direct-origin connection failures with provider logs or another network, then run a small redirect/resource check before any broad crawl.
3. Revisit the five still-unindexed individual project results after Google updates its reports; accepted requests are not a promised deadline.
4. Review the drafted credit requests with the owner before sending. Confirm the AUB recipient through an existing production contact.

The November release and audit records remain dated historical evidence. This record supersedes their inventory and current-host instructions without changing what those earlier checks established.

## Provider root cause and audit safeguards

Later on 4 December, KnownHost confirmed that the connection had been blocked
automatically by Imunify360. Its subsequent access-log evidence identified a
burst of responsive-image requests carrying this session's
`JPB-SEO-Recheck/2026-12-04` user agent. The concurrent SEO resource audit caused
the production connection problem; this supersedes the earlier unknown-cause
assessment. KnownHost removed the block, and focused home-network checks of the
homepage and old-domain homepage redirect passed. A host-wide prevention change
has not been claimed; the provider advised spacing out audit requests.

The original concurrent scratch crawler was archived and disabled. The maintained
public audit commands now share `audit_requests.py`: one URL fetch at a time,
at least 3 seconds after each completed fetch, a default 25-fetch budget, and an
early stop on transport failure or HTTP 403/429/503. Redirect hops remain within
one fetch. This is a conservative local safeguard, not a provider-confirmed rate
limit or a guarantee. Concrete provider request limits are still being sought.

Use `--url` repeatedly to check a small affected set. A selected URL produces one
ordinary audit case, rather than every bot-agent/matrix variant. The `complete`
field applies to that selected plan; `canonical_pages` is the total inventory,
and `canonical_pages_checked` states the delivery audit's actual page coverage.
Without URL selection, the default budget may stop a larger plan early. Partial
reports are retained, labelled with `stop_reason`, and return exit status 2;
they must not be called full-site passes. Full audits require an explicit larger
budget and retain the enforced spacing. Do not run overlapping live audits.

Request pacing, budgets, early stops and report coverage are verified with
offline transport mocks. No broad live crawl is needed to test these controls.
These audit tools and operator instructions are excluded from website deployment;
the production content release remains `7b6f8b4`.
