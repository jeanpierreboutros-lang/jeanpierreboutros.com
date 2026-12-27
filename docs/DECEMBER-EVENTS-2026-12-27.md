# Marwan Khoury and Boudchart - December concert additions

Published 27 December 2026, Asia/Beirut. **Content release `29c9d50` is live on KnownHost.**
cPanel reported deployment complete and Last Deployed SHA
`29c9d506ed5dcf11c3cdee6a84b1705740ef177e`, displaying 27 December 2026,
4:11:01 PM. Local checks, desktop/mobile review and the updated profile passed.

## Confirmed project records

| Artist | Performance | Jean-Pierre's role | Canonical project path |
| --- | --- | --- | --- |
| Marwan Khoury | Casino du Liban Theatre, Jounieh, Lebanon; 18 December 2026 | Monitor engineer for Marwan Khoury | `/projects/marwan-khoury-casino-du-liban-2026/` |
| Boudchart | Beirut Hall Venue, Sin El Fil, Lebanon; 26 December 2026 | FOH engineer | `/projects/boudchart-beirut-hall-2026/` |

The owner supplied both assignments and the day/month. The listings establish
2026 as the matching year. Marwan's venue programme and artwork advertise two
nights, 18 and 19 December; this credit covers **18 December only**. No second
assignment is inferred. Boudchart's record is distinct from his September Beirut
concert and from concerts at other venues.

Event context:

- [Casino du Liban's event programme](https://www.casinoduliban.com.lb/events)
  lists Marwan Khoury's 18-19 December 2026 engagement.
- [Beiruting's Marwan Khoury listing](https://www.beiruting.com/events/44990/marwan-khoury-at-casino-du-liban)
  corroborates the same two-night run and provides the event artwork.
- [Boudchart's TICK'IT listing](https://tickit.co/events/5b4qGwIkXydiYVDXn1lC)
  and [Beiruting's event page](https://www.beiruting.com/events/45051/boudchart-at-beirut-hall)
  identify Beirut Hall and 26 December 2026.

These public sources establish event context; the owner establishes his
engineering role. No equipment, channel counts, additional artists or other
production responsibilities are claimed.

## Images

No performance photograph could be verified as belonging to either exact night
in the accessible results reviewed. The release therefore uses the published
event artwork, explicitly labelled **Event artwork** in the index and details.
The full composition, logos and existing watermark are retained. These images
are project assets; the existing 40-image production gallery is unchanged.

| Local original | Attribution | Original image URL |
| --- | --- | --- |
| `photos/marwan-khoury-casino-du-liban-2026.webp` | PGM / Beiruting | `https://api.beiruting.com/images/1862x873xi/Events-P-1110-639274969933884956.webp` |
| `photos/boudchart-beirut-hall-2026.webp` | Beirut Hall / Beiruting | `https://api.beiruting.com/images/1862x873xi/Screenshot-2026-11-26-080953.webp` |

The existing image pipeline generated five responsive variants per image, at
160, 240, 480, 960 and the capped full width. All earlier manifest entries and
derivatives are retained. The two new images have descriptive alternative text
and intrinsic dimensions; no generative imagery or unrelated concert photo is
used.

## Website and profile updates

- Both projects use the existing project rows, modal details and dedicated page
  layout. Boudchart and Marwan lead the chronological index in that order.
- The FOH filter includes Boudchart; the monitor filter includes Marwan. Existing
  featured selections and other categories remain intact.
- Both artists have role-specific collaboration links. The live-sound service,
  international project directory, metadata, structured data, sitemap and
  supplementary `llms.txt` include the new records.
- The site now contains **62 canonical pages, 50 projects, 45 collaboration
  names and 40 gallery photographs**. Categories are FOH 30, monitors 14,
  broadcast 1, studio 3 and technical 2. Some pre-existing FOH-filter projects
  explicitly credit both FOH and monitors; the filter totals are not a count of
  mutually exclusive engineering responsibilities.
- The one-page profile begins with the two new concerts. All prior extracted
  text is retained. It contains 23 links, including 19 project links. All three
  website download URLs use fingerprint `3572bff9cb85`.

PDF SHA-256:
`3572bff9cb85135fcc51aabb3c0ca368c04263c085747e0c3c6cc0c815061ac2`.

The stylesheet, JavaScript, crawler policy and hosting rules are unchanged.
Generated old project pages may change their displayed index number because the
two newer concerts precede them. Historical event dates and credits are retained.

## Validation

- `python3 build.py` and `python3 check_site.py`: pass for 62 pages, 50 projects,
  metadata, canonicals, links, roles, chronology, image assets and crawler policy.
- Official Schema.org vocabulary check: **7,758 property/domain/range checks
  pass**. This does not claim a new interactive Google validator run.
- All **62 generated documents parse as HTML5 without errors**.
- `node --check main.js` and `git diff --check`: pass.
- Browser review: desktop project rows, both project dialogs, Marwan's desktop
  modal layout, Escape and focus return, 14-project monitor and 30-project FOH
  filters, dedicated pages at 320px/390px, mobile navigation and image loading.
  The reviewed pages have no horizontal overflow; a temporary viewport override
  was reset after testing.
- PDF: one A4 page, both new roles/dates, prior text retained, working local
  project destinations and rendered visual inspection with no clipping or
  overlapping content.

## Publication and rollback

The reviewed commit was pushed to the existing GitHub `main`, pulled into the
KnownHost cPanel repository and deployed. HEAD and Last Deployed SHA matched.
The first Git push timed out; the verified retry succeeded using HTTP/1.1.
No DNS, email, security, billing or unrelated hosting change was made.

Use the repository's bounded `audit_requests.py` runner for production HTTP
checks: one active audit, sequential fetches, at least three seconds between
completed fetches, a small affected-URL budget, and immediate stop on transport
failure or HTTP 403/429/503. Check the homepage, both new project URLs, sitemap,
updated PDF and one responsive image per new project. Reuse unchanged asset
delivery evidence. Do not describe this focused check as a complete crawl.

If a new role, date, image or download is incorrect, revert this content commit,
push and redeploy the resulting HEAD. The deployment does not purge files;
remove only the two new project directories/assets if a full rollback requires
it, preserving unrelated site files. All earlier source artwork and existing
portfolio content remain in Git history.

## Focused production verification

The bounded audit completed **8 of 8 planned fetches**, sequentially with a
three-second interval, no interrupted coverage and no stop condition. All
returned direct HTTP 200 and matched the reviewed local bytes:

- Homepage, including both roles, dates and updated PDF fingerprint.
- Both dedicated project pages.
- XML sitemap containing 62 canonical URLs.
- Updated one-page profile PDF.
- One 960px responsive image for each new project.
- Supplementary `llms.txt`.

The public browser separately showed both entries at the top of the 50-project
index and confirmed that both artwork images loaded. The website was left open
for review. This was a focused release check, not a new full-site crawl,
performance audit, indexing confirmation or search-console submission. Raw
network evidence remains local, outside the public repository.

Documentation-only commits may follow the deployed content commit; those files
are excluded from the website deployment and do not require another deployment.
