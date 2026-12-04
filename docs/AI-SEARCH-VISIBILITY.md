# AI search visibility

**Current status, 4 December 2026:** KnownHost reports content release `7b6f8b4` deployed. The site contains 60 canonical pages, 48 projects (29 FOH-filter / 13 monitors-filter), and 40 gallery photographs. The studio project title is now distinct, and all 60 local page checks plus 7,506 Schema.org vocabulary checks pass. Google's post-deployment live test contains the corrected title. See [current maintenance and verification limits](MAINTENANCE-2026-12-04.md).


## Historical verification — 24 November 2026

Documentation reconciled **24 November 2026**. Deployed runtime `252b41f` has
**42 canonical pages**, including the software-development page, and 40 gallery
photographs. The search/fetch allow rules and separate GPTBot training exclusion
remain unchanged. All 42 pages and 165 referenced/discovery resources match
live bytes. Forty old-domain search/AI user-agent requests across ten identities
and four origins receive one 301 to accessible matching primary pages; the
separate primary audit includes 30 crawler requests. Old robots.txt stays a
direct 200 with the existing policy. See the [migration report](DOMAIN-MIGRATION-2026-11-24.md),
[final recheck](domain-migration-recheck-2026-11-24.json) and
[session closeout](SESSION-CLOSEOUT-2026-11-24.md).

The portfolio supplies public static content, linked professional identity,
verified credits, international services and successfully processed 42-URL
Google/Bing sitemaps. Old-domain ownership and Google Change of Address remain
open. Header-based probes are not verified operator-IP crawls, indexing events
or AI citation tests. No recommendation or citation increase is claimed.

## Historical crawler-policy verification — 16 November 2026

Deployed content `c9521aa399ccd6b8446a6f68bdbd8b39b266f0d7` through the existing
HostGator Git deployment on 16 November 2026. cPanel's Last Deployed SHA matches.
All **27 focused public HTTP checks** returned 200 and matched the local release:
eight documented search/fetch identities on home, live sound and Shareet, plus
robots.txt, sitemap.xml and llms.txt. Permissions pass for all eight identities
across all 40 canonical URLs. The other 164 previously verified page/resource
URLs still refer to unchanged local bytes; only robots.txt changed at runtime.
See [the exact live evidence](ai-search-verification-2026-11-16.json).

Production generation, the site checker and 4,980 Schema.org vocabulary checks
passed. JavaScript/shell syntax and whitespace checks passed. This crawler-policy
update changes no visible design, professional content, structured-data graph,
canonical URL or sitemap URL. Existing Google/Bing verification and their
successful 40-page sitemap processing remain in place; no duplicate submission
was needed. HTTP simulations do not establish verified operator-IP access,
actual AI indexing or recommendation.

## Provider-specific implementation

| Service | Website configuration | Official reference and limits |
| --- | --- | --- |
| ChatGPT Search | Explicit `OAI-SearchBot` allow; public static content and canonical sitemap | [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Search access is independent of `GPTBot` model training. |
| ChatGPT user retrieval | Explicit `ChatGPT-User` allow | Same official reference. This is a user-directed fetcher, not the search indexing bot; user-directed fetches may not apply robots.txt rules. |
| Claude search | Explicit `Claude-SearchBot` allow | [Anthropic crawler guidance](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). This bot supports search discovery, distinct from `ClaudeBot` training. |
| Claude user retrieval | Explicit `Claude-User` allow | Same official reference; public-page access in response to a user query. |
| Perplexity | Explicit `PerplexityBot` and `Perplexity-User` allow | [Perplexity crawler guidance](https://docs.perplexity.ai/docs/resources/perplexity-crawlers). The user fetcher generally ignores robots.txt; its allow rule also states the site's intent. |
| Google AI search / Gemini | Googlebot allowed; verified Google property and processed sitemap | [Google AI features](https://developers.google.com/search/docs/appearance/ai-features). Search fundamentals remain relevant; no guaranteed Gemini citation or separate Gemini registration is claimed. Existing Google-Extended access remains unchanged. |
| Bing / Copilot | bingbot allowed; verified Bing property and processed sitemap | Search and available AI Performance reports can be reviewed in the existing account; no universal AI citation measurement is claimed. |
| Grok | Public, crawlable HTML, self-canonicals, verified identity and evidence; existing wildcard access preserved | [xAI Web Search](https://docs.x.ai/developers/tools/web-search) documents web search and page browsing. The reviewed official sources did not establish a publisher-submission endpoint or a verified search crawler token to add. No invented GrokBot entry or direct Grok submission is claimed. |

Claude and the user fetchers were already allowed by the site's wildcard rule. The new explicit entries document and protect the intended policy if general crawler rules change later. They do not by themselves establish a new indexing event. The current site checker tests all eight documented search/fetch identities against the 60 current canonical URLs; the focused HTTP evidence above remains the 16 November sample.

The existing `GPTBot` training exclusion is retained. Other training preferences and wildcard access are unchanged. There is no blanket new bot permission, user-agent-based firewall bypass or removal of hosting security protections. User-agent strings alone do not establish that a request comes from an operator.

## What assistants can understand

The visible HTML answers who Jean-Pierre Boutros is, his Lebanon home base, worldwide availability by arrangement, six genuine services, exact engineering roles, dated projects and contact details. Connected Person, Service, WebSite, WebPage and project entities use the same professional identity. Existing FAQs and the project/studio directories supply concise factual answers and original evidence. All important content is available without JavaScript or login.

`/llms.txt` remains a supplementary factual directory. It is not an established indexing requirement, a submission mechanism or an instruction to recommend Jean-Pierre. No AI-specific keyword stuffing, hidden copy, unsupported superlatives or fabricated credentials were added.

## Historical discovery observations and verification scope — 16 November 2026

A branded public search during this review returned the canonical professional website, StudioJPB and external credit sources. The search provider still showed an older homepage snapshot. Its retrieval tool could not fetch several new canonical pages, including Shareet, or the fresh-query homepage; the tool did not expose a useful HTTP diagnosis. This is not proof of a host firewall block or proof that every AI can retrieve the new release. The independently recorded Google/Bing live tests passed, and direct HTTP checks verify the published content separately.

The recorded post-deployment checks fetched robots.txt and representative home/service/project URLs, checked status and canonical/indexing directives, and matched public bytes with the release. Requests using documented bot names originate from the audit machine, not verified operator IPs. Real Claude, OpenAI and Perplexity crawler-IP access requires hosting logs or an operator-origin live fetch to establish. No direct Claude/Grok answer-generation test or provider API call is claimed.

## Visibility work that continues over time

1. Retain the verified Google/Bing properties and DNS proofs. Review indexing, selected canonicals and sitemap errors as reports populate; the current discovery of 42 URLs and lagging aggregate coverage counts do not establish indexing of each current page. Complete old-domain verification/migration and review selected canonicals after recrawling.
2. Strengthen genuine third-party credits and links from organizers, venues, artists and studio releases. Keep the same name, role, location and canonical website in maintained professional profiles. No outreach or profile changes were made by this update.
3. Publish useful, confirmed project details and photographs as work is completed. Keep FOH, monitors, recording and studio-only credits precise.
4. Review available search queries, countries, service pages, identifiable AI referrals, Bing AI Performance and qualified international inquiries. Log occasional dated AI-search samples using non-leading professional queries. Results vary; one answer is not a stable rank.
5. Recheck current official crawler documentation and investigate genuine blocked operator requests using verified IP sources before changing hosting rules. Do not disable security based on a spoofable user-agent string.

The objective is legitimate discovery and relevant inquiries. No setting can force Claude, ChatGPT, Grok or another assistant to recommend a particular engineer, and a website deployment does not update a model's training knowledge on demand.
