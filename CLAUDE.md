# CLAUDE.md

This file is read automatically by Claude Code at the start of every session in this repo. Keep it accurate — see "Keeping this file updated" at the bottom.

## What this repo is

Avi Ravishankar's personal site, hosted on GitHub Pages at `avikravi.github.io`. Plain HTML/CSS/JS, no build step, no framework, no npm dependencies for the deployed site itself.

## Files

```
index.html              Home page (bio, experience, skills). As of 2026-08-21, uses the
                         light-editorial design system (see below), not the neon dark one.
projects.html           Project showcase. As of 2026-08-21, uses the light-editorial design
                         system (see below), not the neon dark one.
tracker.html            Live application tracker (reads tracker-data/applications.json)
                         Not linked from the nav bar on purpose — direct-URL-only. Still uses
                         the original neon dark design system — intentionally not converted
                         when index.html/projects.html were redesigned, since its interactive
                         UI (stats grid, status columns, filter chips, resume-tailoring tool)
                         would need separate rework to restyle safely.
                         Also hosts the "Tailor a Resume" tool — see below.
tracker-data/
  applications.json     The tracker's actual data — see schema below
scripts/
  add_application.py    CLI helper to append a new application entry
  kalshi_common.py      Shared logic for /kalshi: groups fills into bets, builds the sanitized
                         data.json, writes it only when the numbers changed. Holds the hand-kept
                         DEPOSITS/CREDITS lists (the Trade API has no deposits endpoint) and the
                         ticker-prefix -> category map.
  kalshi_fetch.py       Live Kalshi Trade API v2 fetch (balance, fills + historical fills,
                         settlements, positions, market/event titles). Run by
                         .github/workflows/kalshi.yml every 6h with KALSHI_API_KEY_ID /
                         KALSHI_PRIVATE_KEY secrets. Signs requests per docs.kalshi.com (RSA-PSS
                         SHA-256, or Ed25519, over timestamp+GET+path-without-query).
                         (Superseded 2026-10-11 by "Kalshi dashboard: exact money" below: zero tolerance.)
                         RECONCILIATION GUARD (2026-10-10): before writing, run() checks
                         expected cash (deposits + credits + sale proceeds + settlement payouts
                         - purchase costs - all fees, from API data alone) against
                         /portfolio/balance, and published net P&L against account value - money
                         in, both within $0.05. On a miss it raises ReconciliationError (exit 1)
                         showing only the totals and diff, and never writes data.json. Success
                         prints one line: "reconciled: cash diff $0.00, net +$X.XX (...)". Keep
                         build_from_api() write-free so this stays testable.
                         TITLES/CATEGORIES/DATES (2026-10-11): titles = TITLE_OVERRIDES (in
                         kalshi_common.py, keyed by ticker, keep < ~40 chars) else the API title; a
                         bare "X wins" gets the event's matchup prefixed ("Dallas at New York G:
                         Dallas wins"). Categories: CATEGORY_OVERRIDES, else parlay legs
                         (mve_selected_legs) when all legs agree, else ticker prefix; KXNCAA ->
                         "College", World Cup parlays -> Soccer. Settled bets' dates come from the
                         portfolio settlement's settled_time, else the market's settlement_ts, else
                         close_time (if past), else the last fill; data.json resolution_dates counts
                         which source each settled bet used. Open-positions total on the page = sum
                         of rows at the current bid; the Account value tile stays on Kalshi's own
                         portfolio_value (what reconciles), with a footnote that they can differ.
                         Workflow runs-on is pinned to ubuntu-24.04.
                         TITLE RULE: ": To Advance:" collapses to ": " ("USA vs Bosnia: USA advances").
                         Parlay titles "yes X,yes Y,no Z" become "Parlay: X, Y, not Z" ("WC Parlay:"
                         when every mve_selected_legs ticker starts with KXWC, or the ticker is in
                         WORLD_CUP_PARLAYS), clipped to TITLE_MAX (40) with "…".
                         LAYOUT (2026-10-11, revised): desktop-first (1280px+), its OWN fixed left
                         sidebar (240px; design pass 2026-10-12): one 16px left edge for title, card,
                         link icons and footer; type scale 12px meta / 13.5px labels / 14.5px links and
                         values / 26px account value, sentence case (no tiny caps). Title + live dot,
                         then an "Account value" card (biggest number in the sidebar,
                         summary.account_value) with aligned label/amount rows Cash, Open at bid,
                         Net P&L (green/red), amounts right-aligned; also in the phone drawer. 5 hash
                         links (14.5px, 40px tall) with
                         inline-SVG icons (#overview #performance #bets #fees #about; active =
                         green left bar + aria-current="page"), "Last updated" at the bottom. No
                         separate Open section: open bets live in Bets (old #open redirects to
                         #bets?status=open). One .panel at a time by location.hash (query part after
                         "?" = Bets filter state); back/forward walk sections, filter changes use
                         history.replaceState. Below 900px the sidebar is an off-canvas drawer behind
                         a "Menu" button in a slim sticky top bar.
                         ACCOUNT CHART (2026-10-12, top of Overview): "Account value over time", data.json
                         account_series from kalshi_common.weekly_account_series(pnl_series): one point
                         every 7 days from the first deposit, plus a final point for today. Each point
                         {date, money_in, pnl, account_value, change} (exact strings; change null on the
                         first): account_value = deposits + credits received by that date + pnl_series
                         running total at that date, so open bets count at cost until they finish; the last
                         point uses net P&L, so it equals summary.account_value (identity-tested). Solid
                         green line with a dot per week + dashed stepped "Money you put in" line, tooltip
                         (value, money in, profit so far, change), "Show weekly values" table (Money put in
                         column hidden below 600px). Card hidden if data.json lacks account_series.
                         write_if_changed ignores the moving last point, like pnl_series.
                         OVERVIEW (2026-10-12 redesign, plain words, same information): (1) hero
                         "Profit after fees" = summary.net_pnl, a one-line meaning (N bets, after every
                         fee, bonus isn't profit), "How it adds up: finished bets (realized) [+ open bets
                         (unrealized) if sold now] − the one-time deposit fee", Kalshi's own open value
                         line and a "N open bets ->" link to #bets?status=open only when bets are open;
                         (2) "Where your account value comes from": You deposited + Referral bonus +
                         Your profit = Account value (cash + open bets), rendered only if it holds
                         exactly via Exact (the card hides otherwise; tested on screen); stacks one row
                         per amount below 600px; (3) Win rate ("X of Y finished bets made money (won,
                         sold early for a gain). Z lost money."), Fees paid ("Without fees you'd be
                         fees.before_fees_pnl", link to #fees), Bets placed (open/all finished, link to
                         #bets); (4) Best/Worst bet; (5) "Profit over time" small step chart with a
                         one-line explanation. The money-equation reuses the Fees page .fee-eq styles.
                         BETS PAGE: every bet ever (no limit). Top: journey timeline (SVG, dot per
                         bet at its event_date = resolved date, or placed date if open; green won /
                         red lost / gray-blue sold / hollow pulsing open; hover tip; drag = date-range
                         brush), range chips (All time, This NFL season, Last 30 days, one per year),
                         "Showing: ... · N bets" + "Reset to all time" (keeps status/categories).
                         Then a status segmented control (All/Open/Won/Lost/Sold, faceted counts) and
                         multi-select category chips. All state in the URL:
                         #bets?status=open&cat=NFL,Soccer&from=YYYY-MM-DD&to=...&range=nfl. Then a
                         color legend and the equation table: Zone A Date | Bet | Side | Contracts x
                         Price | = Stake | + Buy fees | = Cost; Zone B Payout | - Sell fees | = Net
                         payout; Zone C = Profit | Status. "=" columns bold with a subtle background.
                         Colors: money out ink, fees amber ("+"/"-", "$0 maker"), money back teal,
                         profit green/red; open bets: Zone B italic + "live" tag (value at current
                         bid), profit unrealized (lighter, dashed underline). "Open now" group first,
                         then month groups (by event_date, newest first) with month profit, then a
                         sticky footer of exact totals. Every row has a chevron: fills (time, buy/sell,
                         contracts, price, amount, fee, maker/taker) + settlement or live-bid line,
                         which sum exactly to the row; parlays ("Parlay · N legs" + WC/sport tag) also
                         list legs (hit / missed / unknown from mve_selected_legs[].
                         yes_settlement_value_dollars, else the leg market's result) and "All legs
                         must hit to win". The table fits 1280px; narrower, it scrolls inside its card.
                         FEES PAGE (2026-10-12 redesign): (1) "What fees cost you" equation: Before fees
                         − Buy fees − Sell fees − Deposit fee = After fees (= headline net P&L), from
                         data.json fees.before_fees_pnl / buy_total / sell_total (exact, tested on screen);
                         (2) "Where they came from": stacked bar + rows (bar widths use fees.shares, ≈%
                         ratios); (3) "Taking vs. setting a price" (taker/maker in plain words);
                         (4) "Why some bets cost more": Kalshi's taker fee ≈ 7% × price × (1 − price) per
                         contract, examples at 50¢ / 20-80¢ / 5-95¢ (matches the live fills within 0.6¢);
                         (5) "Fees by bet": every bet, most fees first (sorted with Exact.cmp), fee and
                         ≈% of stake (bet.fee, bet.fee_pct_of_stake). If data.json lacks these fields the
                         panel shows an "updating" note instead of breaking the page.
                         JS MONEY MATH: kalshi/exact.js (BigInt, fixed SCALE 18 decimal places,
                         refuses numbers/exponents/longer decimals) is the ONLY money arithmetic;
                         kalshi/bets.js (pure filter/facet/group/totals logic, shared with Node tests)
                         calls it. data.json max_decimal_places must stay <= SCALE (tested).
                         DATA: data.json "bets" = every bet with kind, tag, date, resolved,
                         event_date, title, side, category, status (open/settled/sold/pending),
                         outcome (open/won/lost/sold/pending), unrealized, contracts, remaining,
                         price (null if bought at several prices), stake, buy_fees, cost, payout,
                         sell_fees, net_payout, profit, fills[], settlement, live, legs[] (no tickers
                         or IDs). summary adds unrealized_pnl, started, won/lost/sold/sold_profitable.
                         Nothing filter-dependent is precomputed; the page sums via exact.js.
                         PAGE (2026-10-11): pnl_series is one point per day ({date, day, pnl, items})
                         from daily_series(); the chart is a stepped line (stepped: true = hold the
                         old total until the next day), green fill above $0 / red below, solid $0
                         line, tooltip = date, that day's items, day total, running total. Last
                         point is today and ends at net P&L (open positions' mark is its own item).
                         recent_bets = finished bets only (settled or sold), newest resolved first,
                         showing the resolved date (Bets panel, with Resolved/Payout columns on desktop); pills: settled -> green Won / red Lost, sold ->
                         neutral Sold with profit colored by sign. Hero line is one sentence; the
                         full net-P&L explanation lives in the footer. summary.best_bet/worst_bet
                         ({title, profit}) feed the Best/Worst tiles (.tiles.pair, always 2 across).
  build_sidebar.py      Generates the main-site left sidebar (v7 categories) on all 15 sidebar pages.
                         See "Sidebar v7" under Nav bar consistency.
  commit_data.sh        Workflow's last step: commits + pushes kalshi/data.json only if it changed.
                         Prints exactly one line: "No changes: ..." or "Committed kalshi/data.json as
                         <hash> and pushed." (Kept as a script, not inline YAML, because GitHub echoes
                         an inline run: block's source into the log, which showed the "No changes."
                         text even on runs that committed.)
  kalshi_from_csv.py    Fallback: builds data.json from a Kalshi "Recent Activity" CSV export.
                         Its Amount_In_Dollars column is really the contract count, and
                         Price_In_Cents is ALWAYS the Yes price (a "No" fill at P traded No at
                         100-P; one closing a Yes position sold Yes at P). check_against_app()
                         asserts figures read off the Kalshi app so this can't regress.
                         FEES (Avi's rule, 2026-10-10): every fee TOTAL comes from Kalshi's own
                         record, the CSV's Fee_In_Dollars column in CSV mode or the API's fee_cost
                         in live mode. data.json fees.source says which ("csv_fee_column" /
                         "api_fee_cost"). Kalshi's formula 0.07*C*P*(1-P), unrounded, is used ONLY
                         as cost_fee for an OPEN position's cost basis in CSV mode, because the CSV
                         column runs ~1-2c low and misses the app's display (Golden $1.99, Doubs
                         $2.18, Boston $3.50, $7.67 total, all asserted). Don't chase Canada's 1c.
                         BASIS: every bet row (Open positions and Recent bets) uses the app's basis:
                         cost includes opening fees, payout is net of closing fees, profit = payout
                         - cost. WIN RATE: only sold-early or settled bets count; open positions
                         are excluded and don't block it. Bets with unknown results ("pending", CSV
                         mode only) block the percentage ("N won · N pending API sync"); in API
                         mode it shows "%" plus "N won / N lost · N open". OPEN VALUE (API mode):
                         contracts x current bid for the side held (liquidation value; mid flatters
                         wide spreads, last can be stale); no bid -> "—". CSV mode shows "—". Settled
                         payouts aren't in the CSV, so those bets show "Pending API".
tests/
  test_kalshi_titles.py Title overrides/opponent rule, parlay-leg categories, resolution-date order.
  test_kalshi_series.py Daily step-chart series (one point per day, ends at net P&L).
  test_kalshi_reconcile.py  Offline unittest for the guard (fake API client; a deliberate $1
                         settlement error must block the write). Run: python -m unittest discover
                         -s tests -v. The Kalshi workflow runs it before every fetch.
kalshi/                 URL: /kalshi. Added 2026-10-10. "Avi's Kalshi Tracker", a public, dark,
                         mobile-first dashboard (index.html, vanilla JS + Chart.js 4.4.4 from
                         jsDelivr) that reads kalshi/data.json. Standalone like games/ and agents/:
                         no site sidebar, not linked from nav. Own dark tokens (--gain/--loss etc.),
                         scoped to this page. PRIVACY: data.json must only hold aggregates and
                         per-bet date/title/side/cost/payout/profit/fee/category/status. Never
                         order/fill/market IDs, tickers, or account info. Repo is public, so Action
                         logs are too: the fetch script prints counts only, never bodies/headers.
                         Python in these scripts uses 3+ character variable names (Avi's rule).
                         Don't commit Kalshi CSV exports (gitignored): they contain IDs.
tailor/
  matching-engine.js    Scores master_resume_data.json entries against a pasted job description
  scoring-engine.js     Computes the 0-100 "Check Match Score" fit score (reuses matching-engine.js)
  doc-builder.js        Builds the resume/cover-letter docx.Document objects from selected entries
  app.js                Wires the tracker.html "Tailor a Resume" form to the three scripts above
master_resume_data.json Source-of-truth for Avi's real resume content (see below)
AvinashResume2026.pdf   The single, canonical resume — linked from the "Download Resume" nav
                         button on all three main pages. As of 2026-08-10, Avi consolidated
                         what used to be two separate resume PDFs (AvinashResume.pdf and
                         Avinash_Resume_2026.pdf, both now deleted) into this one file, which
                         is the ultimate source of truth for both content and formatting.
nano.png / nano-header.png  Source and resized product photos used in the case study header
                         (nano-header.png is referenced with an absolute /nano-header.png path
                         from hp/case-study/index.html, which lives two directories deep).
hp/                      All of Avi's HP application material, as of 2026-08-22. Every page here
                         shares one persistent left sidebar nav (see "The /hp section" below).
  index.html             URL: /hp — Home. Static reference table itemizing every skill/
                         requirement/responsibility from a specific HP job posting (Principal
                         Technical Product Marketing Manager, AI Solutions) as one row each.
                         No JS beyond the shared sidenav toggle, no localStorage, no edit UI —
                         the right-hand "How I Qualify" column is plain HTML that Claude Code
                         updates directly as Avi describes his experience in chat and it's
                         mapped to the matching row(s). As of 2026-08-23 this page was converted
                         from its own separate HP-brand-blue design to the shared light-editorial
                         tokens below (same as the other /hp pages) — the table's sticky header
                         and requirement links now use `--blue` (#1967b1) instead of HP's
                         #0096D6, and the old top brandbar strip was removed. HP-blue lives on
                         only in the persistent sidebar shared by every /hp page. Writing style
                         for the "How I Qualify" column: short, complete sentences. Never use a
                         dash (em dash or "--") to join two clauses; split into separate
                         sentences instead. As of 2026-09-23, added a dedicated "Computer Vision &
                         Object Detection" category (7 rows: Classical Computer Vision, Deep
                         Learning Object Detection, Open-Vocabulary & Zero-Shot Detection, Video
                         Object Tracking & Counting, Structured Data Extraction from Video, AI
                         Hardware Scaling Analysis), placed right after "Expert-Level Concept
                         Areas" and before "Experience Requirements" — each row cites specific,
                         real, verified numbers from the object-detect-level-1 through -10 project
                         (e.g. "8 faces detected," "5 real traffic clips," "past 275mph") and
                         links directly to the matching `/hp/object-detect-level-N` page(s) or
                         `/hp/object-detect-summary`. Also appended one linking sentence each to
                         three existing rows that already touched this territory rather than
                         leaving them stale: "AI Inference & Model Serving" (links to the Summary
                         page as an expansion of the existing Mesos edge-CV bullet),
                         "Model Evaluation & Deployment" (cites the project's re-run/verify
                         discipline and the two inaccuracies plus the BoT-SORT/ByteTrack error it
                         caught), "Model Fine-Tuning & Optimization" (cites the real YOLO-World
                         confidence-threshold tuning and Grounding DINO duplicate-suppression
                         work), and "GPU/CPU concepts" (cites the Intel-Mac CPU-only constraint
                         that drove model-size choices and fed the Level 9 hardware-scaling
                         writeup). Don't fabricate new numbers if this section is extended later;
                         pull only from what the object-detect-level-N pages and CLAUDE.md's own
                         per-level notes already state as verified.
  case-study/index.html  URL: /hp/case-study. Working case study on the HP ZGX Nano AI Station
                         (feedback/positive-review scraper boxes, personal research, competitor
                         tracker). Originator of the light-editorial design system: as of
                         2026-08-21, index.html and projects.html were redesigned to match this
                         page's tokens, typography, and flat divided-list layout (see below). As
                         of 2026-08-22 its "Use Cases" tab was split out to hp/use-cases/ — this
                         page now has 4 tabs (Feedback, Positive Reviews, Research & Interviews,
                         Competitor Tracker), numbered 1-4; don't reuse "Box 4" for anything else
                         here since Use Cases' own text still refers to itself as Box 4 on its
                         own page, and this page's avi-review text references "Box 1"/"Box 2"
                         (Feedback/Positive Reviews) by number in several places — keep those two
                         numbers stable if you ever reorder tabs again. Competitor Tracker was
                         refreshed 2026-08-25 for a presentation, then again 2026-08-26 for
                         interview prep: added AMD's Ryzen AI Halo (first non-GB10 competitor,
                         ships with Windows as an option, unlike every GB10 box), ServeTheHome's
                         follow-up review of the shipping Lenovo ThinkStation PGX, and NVIDIA's own
                         Feb 25, 2026 DGX Spark Founders Edition price hike ($3,999 to $4,699,
                         memory supply constraints) — note that NVIDIA's own post explicitly says
                         that price change does NOT apply to OEM GB10 systems like the ZGX Nano, so
                         don't conflate the two if this gets updated again. Also updated the May 31
                         RTX Spark entry to note HP itself is a confirmed RTX Spark OEM partner for
                         fall 2026. Feedback/Positive
                         Reviews were re-checked against fresh search results but no new
                         independent ZGX-Nano-specific reviews turned up since the original Oct/Nov
                         2025 batch (Notebookcheck, ServeTheHome, StorageReview, Global Nerdy) — one
                         candidate claim (VRM temperatures under sustained overclock, from
                         aigigabit.com) was deliberately excluded because that domain now redirects
                         to an unrelated finance subdomain and couldn't be verified directly; don't
                         add it back without a trustworthy live source.
  use-cases/index.html   URL: /hp/use-cases. 10-industry potential-use-case review for the ZGX
                         Nano (industry chip switcher, one panel per industry), split out from
                         case-study/index.html into its own page on 2026-08-22 so it could get
                         its own sidebar nav entry. Uses the same light-editorial tokens and
                         industry-panel/evidence-tag/strength-meter CSS as the case study — keep
                         both in sync if you touch that CSS. As of 2026-08-23, each industry
                         panel's "Avi's review" and "HP's claim" paragraphs are each wrapped in
                         their own `.example-card` (bordered, rounded, white for `.avi`, light
                         gray `#fafafa` for `.hp`) instead of flowing as plain divided text — a
                         deliberate one-off exception to the site's usual "flat divided list, no
                         boxed cards" rule (see Design system below), scoped to this page only,
                         per Avi's explicit request. Where a `<p class="cite">` follows a
                         `<p class="hp-claim">`, it's nested inside that same `.hp` card as a
                         footer (small text, divider line above) rather than floating on its own
                         — if you add a new industry with a citation, wrap it the same way.
                         Energy is the first chip/panel (reordered from Healthcare on
                         2026-08-23, also per Avi) — both the `industry-nav` button order and the
                         `industry-panel` div order were changed, and `ind-energy` carries the
                         initial `active` class on both. Its text references "Box 1, item NN"
                         and "Box 2, item NN" throughout, meaning specific numbered findings on
                         the case-study page; the panel-desc links to /hp/case-study for context.
  youtube/index.html     URL: /hp/youtube. Youtube playlist of Avi's AI/ML project videos — a
                         two-column layout (`.yt-layout`) at >=760px: a vertical "All Videos"
                         list (`.yt-list`, 300px wide) on the left, one mini card per video
                         (thumbnail + title, stacked top-to-bottom, scrolls internally past
                         640px tall), and the "now playing" iframe player (`.yt-player-col`)
                         filling the rest of the row on the right — deliberately much bigger
                         than the list, since that's the whole point of the layout (2026-08-23,
                         per Avi: put the list in what used to be dead white space next to a
                         small player, then let the player use the space that frees up). Below
                         760px both columns collapse to a single column via `flex-direction:
                         column`, with the player showing first (CSS `order`, not DOM order, so
                         markup order is list-then-player but visual order flips per breakpoint
                         — keep that in mind if you edit the HTML, since it no longer matches
                         reading order 1:1). List built from hp/youtube/videos.json (see below);
                         clicking an item swaps the iframe's src (autoplay) and highlights the
                         active item. No embedded YouTube Data API/key — see "The /hp section"
                         below for why. As of 2026-08-25, the first three items in the list are
                         hardcoded, non-YouTube videos, written directly into `#ytGrid`'s HTML
                         ahead of the dynamically-loaded YouTube ones (in this order: "P66 Vessel
                         Integrity Intelligence," then "Teaching Robots Tissue Mechanics with ML,"
                         then "Card Database App"): Loom embeds, each with
                         `data-embed="loom"` and `data-loom-id="..."` instead of `data-id`. Each
                         has a real thumbnail `<img>` pulled from the video itself — the guessed
                         CDN pattern (`cdn.loom.com/sessions/thumbnails/{id}-00001.jpg` /
                         `-with-play.gif`) 403s, but Loom's oEmbed endpoint
                         (`https://www.loom.com/v1/oembed?url=https://www.loom.com/share/{id}`)
                         returns a working `thumbnail_url` (`cdn.loom.com/sessions/thumbnails/{id}-
                         {hash}.gif`, an animated GIF) — hit that endpoint for any new Loom video's
                         id to get its real thumbnail before hardcoding a card, rather than
                         guessing the URL or leaving a plain color box. Only the P66 card carries a
                         small blue "Featured" tag next to its title (via a
                         `<span class="featured-tag">` inside `.video-card-title`) and is `active`
                         by default, so it's what plays when the page loads — the other two Loom
                         cards are plain, unfeatured list items. Avi explicitly rejected an earlier version
                         of the featured treatment (a separate bordered box above the whole
                         list/player layout) — he wanted it to stay inside the existing list, not
                         become a new visual element, so don't reintroduce a standalone featured
                         section without being asked again. The shared `playVideo(card)` function
                         (takes the clicked card element, not just an id) branches on
                         `card.dataset.embed` to build either a `loom.com/embed/{id}` or
                         `youtube.com/embed/{id}?list=...` src. It also updates the `#videoNote`
                         paragraph below the player: for a `loom` card it reads
                         `card.dataset.noteText`/`card.dataset.noteHref` if present (only the P66
                         card sets these, linking to `/hp/p66-example`) and clears the note
                         entirely if absent (the other two Loom videos have no write-up page, so
                         their note is blank — don't invent one); for a `youtube` card it always
                         shows "Open the full playlist on Youtube." Dynamically-added YouTube cards
                         get `data-embed="youtube"` and are never active by default (the featured
                         Loom card owns that). `hp/youtube/videos.json`'s own order matters too —
                         it's currently `[Forecast 48, Academic Paper Review]` so the full on-page
                         order reads P66 → Teaching Robots Tissue Mechanics with ML → Card Database
                         App → Forecast 48 → Academic Paper Review, per Avi's explicit ordering
                         request (five videos total as of 2026-08-25); keep the three hardcoded
                         Loom cards and this JSON order in sync if the sequence ever changes again.
                         If Avi wants to add another non-YouTube featured or regular video, copy
                         one of these three hardcoded `<button class="video-card">` blocks and wire
                         up `playVideo`'s `loom` branch accordingly — don't try to route a
                         non-YouTube video through `videos.json` (that file only supports YouTube
                         IDs).
  youtube/videos.json    Manually maintained list of {id, title} for the /hp/youtube thumbnail
                         grid, fetched client-side with a plain relative fetch() (same file://
                         caveat as tailor/app.js — serve over HTTP(S) to test locally). Update
                         this file yourself whenever Avi says he's added a video to the actual
                         Youtube playlist; there's no automatic sync (see below). Thumbnails are
                         rendered via YouTube's public https://img.youtube.com/vi/{id}/hqdefault.jpg
                         — no API key needed for that part.
  ai-research/index.html URL: /hp/ai-research. Added 2026-08-23. Embeds Avi's summer 2026 Rice
                         University surgical-robotics research (a synthetic soft-tissue
                         deformation dataset/viewer) directly in-page via an <iframe> pointed at
                         https://avikravi.github.io/surgical-robotics-tissue-sim/dataset_viewer.html
                         — a live page in a separate repo, same GitHub Pages account, so no
                         X-Frame-Options/CSP block (verified: `curl -sI` on that URL returns no
                         framing-restriction headers). The iframe'd page keeps its own dark
                         teal design system; don't try to reskin it from here. A "sim-note" link
                         below the iframe opens the same URL in a new tab as a fallback. This is
                         the same project index.html/projects.html already link to externally
                         under "Research" in their own nav (see "Nav bar consistency" below) —
                         this page just embeds it instead of linking out.
  p66-example/index.html URL: /hp/p66-example. Added 2026-08-23 as a sixth flat sidebar item
                         (briefly visually nested under "AI Research" via a `.hp-nav-sub` indent
                         class, same day — Avi asked for it flat instead, so that class was
                         removed from all six /hp pages; don't reintroduce it unless asked again).
                         Describes
                         an independent pressure-vessel integrity prototype (ML corrosion
                         prediction, fleet risk dashboard, ASME/API standards reference) from
                         github.com/avikravi/p66-vessel-integrity — explicitly NOT affiliated with
                         Phillips 66, built on synthetic data only; keep that disclaimer visible if
                         you edit this page's copy (the embedded app repeats its own version of
                         this disclaimer in a banner at the top, so it's stated twice by design).
                         The repo is a Next.js app with no `output: 'export'` config, so it can't
                         be a static GitHub Pages embed like hp/ai-research's — instead, as of
                         2026-08-23 Avi deployed it to Vercel (`.app-embed` iframe pointed at
                         https://p66-vessel-integrity.vercel.app, the stable production domain —
                         not the per-deployment `*-<hash>-avikravi-gmailcoms-projects.vercel.app`
                         URL Vercel also shows, which changes on every deploy). Verified via
                         `curl -sI` that Vercel doesn't send X-Frame-Options/CSP frame-ancestors,
                         so it frames fine. If Avi redeploys under a different Vercel project/team
                         and the domain changes, update the iframe `src` and the "Open the app in
                         its own tab" link inside `.app-note` (same URL, two places in this file —
                         the other `.app-note` link points to the GitHub repo, not Vercel, so leave
                         that one alone) together.
  30-60-90/index.html    URL: /hp/30-60-90. Added 2026-08-27, cut to a terse bullet-first plan
                         2026-09-16, then RESTRUCTURED 2026-11-11 into a role-alignment doc for Avi's
                         call with his hiring manager, Stephanie. Framing: an alignment doc, not a pitch,
                         "what I've heard so far", every claim tagged so she can correct it. Role title
                         is "Product Marketing Manager, AI Solutions – Robotics & Manufacturing" (the old
                         Principal TPMM title and Req # are gone from this page; other /hp pages still
                         use the old title). Sidebar label stays "30/60/90 Plan". Section order:
                         header (Day 1/30/60/90 .arc-timeline kept) -> Purpose (2 sentences + badge
                         legend) -> Role Vision (on-prem vision AI, data sovereignty, crawl-walk-run
                         Nano -> Fury) -> 30/60/90 Plan (one .phase-card per phase: Objective, Key
                         activities, Deliverables, Target; content is the old 90-day arc) -> How We'd Measure Success (same .metrics-grid tiles; proposed, never fake
                         numbers) -> Other Ideas (academic channel starting with Rice, OEM reality,
                         NVIDIA, positioning-as-a-system, re-baseline) -> Discussion Topics LAST (5
                         questions, .topic-list: Scope, Six months in, Stakeholders, Resources, Risks;
                         Priorities and 12-month KPIs were removed 2026-11-12 per Avi). Removed per Avi: Next Steps & My Ask (2026-11-11), What I've
                         Heard So Far, Risks & Dependencies and Day 1 Hypotheses (2026-11-12; their CSS
                         was removed too).
                         Days 1-30 phase is titled "Learn, Map, and Build from Day 1".
                         2026-11-12: all copy cut ~30% (1,018 -> 724 words) per Avi; same sections. The legend no longer shows Confirmed (nothing on the page uses it now).
                         Only facts Avi stated are tagged Confirmed; everything else is Hypothesis or
                         Question. Don't upgrade a tag without Avi saying so.
                         CAPTURE BOXES: .capture (dashed, light-tinted) holding a contenteditable
                         .capture-field with a data-note key; text saves to localStorage under
                         "hp-align-note:<key>" (plain text, paste is forced to plain text). Labels:
                         "Her words:" (topics), "Stephanie's input" (under each phase),
                         "How Stephanie defines success" (metrics). (The old unlabeled Role Vision box is now her notes block.) A sticky .doc-bar at the top of .hp-main holds the "Hide notes"
                         toggle (#notesToggle): it adds body.notes-hidden, which hides every field's
                         text but keeps empty boxes, and is remembered (hp-align-notes-hidden) so a
                         refresh mid-screen-share stays hidden. Notes live only in that browser; never
                         put Avi's notes into the HTML. No new dependencies.
                         STEPHANIE'S NOTES (2026-11-12, after the call, at Avi's explicit request; this
                         overrides "never put notes into the HTML" for these): her filled-in boxes are now
                         static .her-notes blocks (solid, blue left bar, label + list; ol for "How
                         Stephanie defines success") in place of their capture boxes: after Role Vision
                         ("Stephanie on the role"), under each phase, under metrics, and on topics Six
                         months in / Resources / Risks. Only typos were fixed; don't add to her words.
                         Scope and Stakeholders are still empty editable capture boxes. Hide notes hides
                         .her-notes lists too.
                         Still true from earlier versions: no compensation figures anywhere; don't fill
                         the .confirm-blank lines in Other Ideas; short sentences, no walls of
                         text.
  object-detect-summary/index.html  URL: /hp/object-detect-summary. Added 2026-09-20 as a
                         6-level placeholder breakdown, expanded 2026-09-21 to 10 levels, then
                         completely rewritten 2026-09-21 with Avi's real project content (he
                         supplied a full reference doc — `~/Downloads/project_reference.md` — plus
                         the actual code/images/CSVs from his local `objectdetect/` project folder,
                         which sits untracked alongside this repo; see `.gitignore`). This is a
                         real take-home deliverable for an HP Principal TPMM, AI Solutions
                         interview (round 4): a progressive 10-level object detection/counting
                         project, classical CV -> learned classifiers -> deep learning ->
                         open-vocabulary detection -> video tracking -> hardware-scaling analysis.
                         Page structure: dek states the assignment context (no compensation/dates,
                         per the site's usual rule — see Conventions below); an `.intro-video`
                         block (added 2026-09-22, per Avi: "high up... the first thing he clicks
                         on") comes immediately after the header, before any other content —
                         a "Watch First" `.video-eyebrow` (small play-icon SVG + blue uppercase
                         label) over a single `.video-embed-single` (same dark `#0a0a0f`/rounded/
                         `aspect-ratio: 16:9` language as the `.video-embed` component used on
                         Levels 7-8, but its own class since this is a lone hero embed at
                         `max-width: 840px`, not a grid tile) embedding Avi's own YouTube video of
                         himself walking through the project (`owyWbPvuC4k`) for Anbu, the
                         evaluator, with a one-line caption underneath. Deliberately placed before
                         the intro paragraph, Environment panel, and roadmap table — nothing sits
                         above it except the page header. Fires the same lazy-`onload`
                         `embed_viewed` GA4 event pattern as other embeds (`embed_name:
                         'summary_intro_video'`). This file isn't part of `build_levels.py` (that
                         script only generates `object-detect-level-1` through `-10`) — it's
                         hand-edited directly, and as of 2026-09-21 it's also been reformatted by
                         Avi's own editor (Prettier-style: double quotes, multi-line attributes,
                         2-space indent) in an out-of-band `git commit -m "Edits"`, unlike every
                         other page in this repo which stays single-quote/4-space. Match that
                         formatting when editing this specific file rather than reverting it to
                         the rest of the site's style. An "Environment"
                         panel documents the real constraint that shaped every later level (Intel
                         Mac, Python 3.11, `torch==2.2.2` ceiling since PyTorch dropped Intel Mac
                         support at 2.3, which cascades into numpy `<2`, opencv-python `<5`, and
                         `transformers==4.46.3` pins — Level 6's own dependency-conflict story
                         links back here rather than repeating it); a "Level Roadmap" `.level-table`
                         (Level/Approach/Status, styled like hp/index.html's job-fit table) with
                         all ten rows, every one `Done`; an "Overall Narrative Arc" panel
                         reproducing Avi's own framing verbatim (the L1->L10 technical progression,
                         and the "every level has an honest documented limitation" theme running
                         through the whole project) — if a level's content changes, keep this
                         panel's per-level callouts (tilted faces/L1, zero-detection/L2,
                         wrong-viewpoint/L3, missing vocabulary/L4, language-matching/L5,
                         compute cost/L6, motorcycle filter/L7, approximate speed/L8) in sync with
                         what that level's own page actually says. Below that, a `.panel-empty`/
                         `.empty-tag` placeholder ("Slides Coming Soon") still waits for the actual
                         deck — unrelated to the 10 levels, don't remove it just because the levels
                         are now filled in.
  object-detect-level-1/index.html through object-detect-level-10/index.html  URLs:
                         /hp/object-detect-level-1 through -10. All ten fully written up
                         2026-09-21 from Avi's real project (code, results, and — for most levels —
                         actual demo images copied in from his local `objectdetect/` folder as
                         siblings of each page's `index.html`; e.g. `hp/object-detect-level-1/
                         output.jpg`). Large source assets (some images were 8256x5504 / 20MB+;
                         one was a PNG mislabeled with a `.jpg` extension; videos ran 7.7MB-626MB)
                         were NOT committed as-is — oversized/mislabeled images were resized and
                         properly re-encoded as JPEG with macOS `sips` (max ~1600px wide, ~75-80%
                         quality) before copying in, and the Level 7/8 videos were left out
                         entirely (see below — Avi is uploading them to YouTube instead). Every
                         level with a result image also got its matching **unannotated original**
                         copied in and shown as a `.image-pair` "Before"/"After" (added 2026-09-21
                         per Avi's request) — matching the raw source to the right result took real
                         visual verification (e.g. Level 2's `people1.jpg`/`people4.jpg` inputs
                         needed to be checked against `output1.jpg`/`output4.jpg` to confirm which
                         paired with which; don't assume filename order implies pairing on a level
                         you haven't verified).

                         **CAUTION — these 10 pages are generated from one local Python script**
                         (in a scratchpad dir, not tracked in this repo) that rewrites all 10 files
                         at once from hardcoded per-level content strings. This already caused one
                         real problem (2026-09-21): Avi opened `hp/object-detect-level-2/index.html`
                         himself and manually removed its "Flag for Avi" `.confirm-box` (a plain
                         `git commit -m "Edits"`, not a Claude Code change), and a subsequent
                         Claude Code regeneration of all 10 pages — done to reorder Level 3's
                         content, unrelated to Level 2 — silently re-added that box, since the
                         generator script still had the old content and had no way to know about
                         Avi's out-of-band edit. Caught and re-fixed the same session, but the
                         lesson stands: before regenerating any of these pages from such a script,
                         check `git log --oneline -- hp/object-detect-level-*` (and the summary
                         page) for commits not authored by that regeneration process, and fold
                         any real edits found there into the script first — don't assume the
                         script's last-known content is still accurate just because you wrote it.

                         **Anomaly-tag audit (2026-09-22).** Avi liked the `.anomaly-tag` treatment
                         enough to ask for it "wherever it applies" across all ten levels, which
                         prompted a full re-read of every level's actual content against a specific
                         definition: an anomaly case is a *deliberate, out-of-domain probe* — Avi
                         intentionally threw something unrelated to the project's real domain at a
                         working detector just to see what it would do, expecting (and getting) a
                         null/negative result. Only two qualify: Level 3's aerial photo and Level
                         7's Clip 3 (oranges), both already tagged. Cases that look similar but
                         don't qualify, on purpose — don't tag these if revisiting this later: Level
                         2's zero-detection portrait (a real failure mode on an in-domain subject,
                         not an unrelated probe), Level 4's COCO vocabulary gap (the project's
                         central finding, not a side-test), Level 5's zero-detection on the
                         synthetic render (one of four *systematic* test images reused across
                         Levels 5-6, not a one-off curiosity), and Level 8's uncalibrated Clip 4
                         speeds (a data-quality caveat within the same clip type, already covered
                         by its own `.balance-note`). If a genuinely new anomaly case is added to
                         any level later, apply `.anomaly-tag` (text) or `.video-anomaly-tag`
                         (media tile) using this same test, not just "this result was unexpected."

                         **Terminal output (added 2026-09-21).** Levels 1-6 each show a real,
                         verified "Terminal output" block (`.output-label` + `.code-block.terminal`
                         — same dark container as the source-code `.code-block`s, but with green
                         `#7ee787` text instead of gray, to read as "what it printed" rather than
                         "what I wrote") right after their image(s). This is genuinely captured
                         console output, not invented: Avi's `objectdetect/` project has a working
                         Python 3.11 venv, so each level's detection script was re-run from a
                         sanitized copy (original `cv2.imshow`/`cv2.waitKey`/`cv2.destroyAllWindows`
                         calls stripped out first, since those block on a GUI window and would have
                         popped a live window on Avi's screen if left in) against the exact same
                         input image already on the page, and the real stdout was pasted in
                         verbatim. Re-running caught two inaccuracies inherited from Avi's own
                         reference doc that the initial page copy had repeated without independently
                         verifying against the actual output image: Level 2's "success case" is
                         `people1.jpg` -> 4 pedestrians detected (not "6-8" as the reference doc
                         estimated), and Level 5's `output1.jpg` result is person/helmet/electrical
                         cabinet/pallet jack — it does NOT include "safety vest" despite that being
                         one of the model's searched-for classes; the page copy was corrected to
                         match the verified console output instead of the unverified prior claim.
                         If any level's image or claimed numbers are ever edited again, prefer
                         re-running the underlying script (from within its own `objectdetect/levelN/`
                         directory, with a sanitized no-GUI copy, e.g. `sed -e '/cv2\.imshow/d' -e
                         '/cv2\.waitKey/d' -e '/cv2\.destroyAllWindows/d'`) over trusting prose
                         descriptions, exactly like this pass did. Levels 7-10 don't have a terminal
                         output block: 7-8 are video (reprocessing a full clip to capture its
                         console summary is a heavier, slower job than a single image and hasn't
                         been done yet — a reasonable follow-up if Avi wants it); 9-10 are writeups
                         with no script to run. Content by level:
                         L1 Haar Cascade (hand-designed features, learned classifier, faces) — Done.
                         As of 2026-09-22, corrected from an earlier "classical, fixed rules, no
                         learning" framing after an ML-engineer review: Viola-Jones does learn —
                         AdaBoost selects which Haar rectangle features are discriminative and trains
                         the cascade stages from labeled examples. What's hand-designed is the
                         rectangle feature template, not the classifier. Correct arc: Haar (L1) and
                         HOG (L2) are the same category, hand-designed features + a learned
                         classifier, differing in feature quality (intensity contrast vs. gradient
                         orientation) and classifier type (AdaBoost cascade vs. SVM) — not in
                         whether learning happens. YOLO (L3+) is the real jump: learned features +
                         learned classifier, end-to-end. This page's dek, Approach panel-body, and
                         Limitations list were all reworded to state this correctly; don't reintroduce
                         "no learning"/"fixed rules" language for L1 without re-deriving why it's
                         wrong (see the corrected panel-body prose on the live page for the accurate
                         version). Before/after pair:
                         `face_sample.jpg` (original) / `output.jpg` (annotated). Terminal output:
                         8 faces detected, with each box's real pixel coordinates.
                         L2 HOG+SVM (learned classifier, hand-crafted features, pedestrians) — Done.
                         As of 2026-09-22, its Approach panel-body's L1/L2/L3 comparison sentence was
                         also corrected alongside L1's fix above (it previously said "Level 1 was
                         fixed rules end to end," which is the same inaccuracy) — see the L1 note.
                         Two separate before/after pairs under their own subheadings: "Success case"
                         (`people1.jpg` / `output1.jpg`, terminal output: 4 pedestrians after NMS)
                         and "Zero-detection case" (`people4.jpg` / `output4.jpg`, terminal output:
                         0 pedestrians — captioned as identical to the input, since nothing was
                         detected to draw). IMPORTANT DISCREPANCY (context, not currently shown on
                         the page): Avi's project notes describe the zero-detection case as "a wide
                         traffic-camera shot with small, distant cyclists," but the actual saved
                         file is a close-cropped group portrait, not a traffic scene — the page
                         describes what the image actually shows (a crop with no legs/torso for the
                         pedestrian detector to match) instead of the notes' description. An
                         on-page `.confirm-box` ("Flag for Avi") originally called this mismatch out
                         explicitly; Avi read it and removed the box himself (2026-09-21, a manual
                         edit — see git history, not a Claude Code change) without supplying a
                         replacement cyclist image, so treat this as acknowledged/accepted rather
                         than an open item — don't re-add that confirm-box. If Avi ever does supply
                         a real cyclist image (with its own unannotated original), swap both in as
                         the zero-detection case instead of the current portrait.
                         L3 YOLOv8 general detection (COCO, 80 classes) — Done. Two results, in
                         this order (per Avi, 2026-09-22): the highway-camera result comes first,
                         shown as a before/after pair (`traffic.jpg` / `traffic_output.jpg`, 9
                         vehicles — terminal output confirms the exact real Ultralytics print
                         format, "7 cars, 1 bus, 1 truck", matching the page's prose exactly);
                         the aerial/broccoli-false-positive result comes second, explicitly labeled
                         as an anomaly with an inline `.anomaly-tag` badge (Avi specifically liked
                         this treatment, 2026-09-22 — amber `#a8461f`, `9.5px` uppercase text,
                         `3px 8px` padding, pixel-identical to Level 7's `.video-anomaly-tag`
                         values so the two read as the same design element even though one is a
                         plain inline-block span next to `.panel-title` text and the other is
                         absolutely positioned over a video tile — there's no image here to
                         overlay, hence the two variants) — Avi confirmed he isn't sending that
                         image, so this is text-only by design, not a gap: no `.confirm-box`
                         asking for it anymore. If Avi ever does send the aerial photo, add it as
                         a normal `.level-image` (no "before" needed if he only has the annotated
                         result) but keep the anomaly framing and second position, matching how
                         Level 7's Clip 3 anomaly is still visually flagged even though it has
                         real footage. `.balance-note` ties the two results together (viewpoint
                         sensitivity) and still works regardless of which one is listed first.
                         L4 YOLOv8 on a real manufacturing scene — Done. The project's pivot point:
                         before/after pair (`warehouse.jpg` / `output.jpg`), result is `person: 3`
                         and nothing else (terminal output confirms this exactly), `.balance-note`
                         explains COCO's missing industrial vocabulary. Don't soften this framing —
                         it's what the rest of the project (L5, L6) directly responds to.
                         L5 YOLO-World (open-vocabulary) — Done. Iteration history as a
                         `.result-list` (confidence threshold, over-generic "box" term, imgsz),
                         "final clean result" shown as a before/after pair (`warehouse1.jpg` /
                         `output1.jpg` — person/helmet/electrical cabinet/pallet jack all correctly
                         boxed; terminal output verified this is `person: 4, helmet: 2, electrical
                         cabinet: 2, pallet jack: 1` — see the "IMPORTANT" note above, this page
                         copy used to also claim "safety vest" and that was wrong), plus a third,
                         separate image (`output3.jpg`, no "before" pair — it's already unannotated
                         since nothing was detected, terminal output confirms 0 objects) showing
                         zero detections on a synthetic 3D-rendered warehouse scene, deliberately
                         set up as a cliffhanger into Level 6.
                         L6 Grounding DINO (stronger open-vocabulary) — Done. Dependency-conflict
                         story (transformers 5.x needs torch>=2.5, pinned to 4.46.3 instead — links
                         back to the Environment panel on Summary rather than repeating it), custom
                         cross-class duplicate suppression, and the "standout result": its own
                         before/after pair (`warehouse3.jpg` / `output3.jpg`, both local to this
                         page's folder — `warehouse3.jpg` was recovered from a PNG mislabeled
                         `.jpg` and properly re-encoded) showing cardboard box/crate/pallet
                         truck/cabinet all correctly found (terminal output gives the precise
                         breakdown: `hand pallet truck: 1, cardboard box wooden crate: 2, electrical
                         cabinet: 4, cardboard box: 1`), followed by a plain-text callout (not a
                         second image) noting Level 5's YOLO-World found nothing on this exact same
                         image, linking to `/hp/object-detect-level-5`. This replaced an earlier
                         version that cross-referenced Level 5's image directly via an absolute
                         path — now each level's images are self-contained in its own folder, which
                         is more robust if either page's assets ever change.
                         L7 Video object tracking + counting (YOLOv8 `model.track()`, BoT-SORT) —
                         Done. As of 2026-09-22, corrected from an earlier "ByteTrack" label after
                         an ML-engineer review of the code: no `tracker=` argument is passed to
                         `model.track()` in either `detect_video_tracking.py` (L7) or
                         `detect_video_speed.py` (L8), so both actually run on Ultralytics' default
                         tracker, BoT-SORT, not ByteTrack — BoT-SORT extends ByteTrack's association
                         logic with camera-motion compensation and optional re-ID. This page's dek,
                         panel-desc, code-block comment, and meta description, plus the Summary
                         page's roadmap-table row, were all updated to say BoT-SORT; before saying
                         "ByteTrack" (or any tracker name) anywhere on this site again, verify it
                         against the actual `tracker=` argument (or its absence) in the source
                         script, not against what a comment or prior page copy claims. The same
                         review also caught that "unique track IDs" (this page's per-clip totals,
                         and L8's "Total vehicles tracked" figures) is an upper-bound estimate, not
                         a verified physical count — an occluded vehicle that the tracker loses and
                         reacquires gets a new ID and is counted twice. Both L7 and L8 now carry a
                         `.balance-note` making this explicit, with L7's noting line-crossing/zone
                         counting as the production-grade alternative (robust to track fragmentation
                         since a fragmented track still only crosses the line once) and L8's
                         cross-referencing L7's fuller explanation rather than repeating it. A
                         debugging note about an early motorcycle-filtering oversight (COCO
                         class ID 3 missing from the filter dict, not a detection failure) — as of
                         2026-09-22 this is now visibly backed by real data: Clip 5's terminal
                         output shows `motorcycle: 2 unique`, the only one of the 5 clips with any,
                         consistent with the note's claim that motorcycles are rare/low-confidence
                         relative to cars even after the filter fix. The page's original "Result:
                         46 unique vehicles across a ~800-frame clip" line was a vague, unverified
                         claim from Avi's early notes (no clip number given) that didn't cleanly
                         match any of the 5 real per-clip logs once Avi supplied them — replaced
                         with a "Results:" line citing the real range across all 5 clips (0 to 279)
                         instead of one unsourced number; don't reintroduce a claim that isn't
                         traceable to a specific clip's terminal output. As of
                         2026-09-21, a "Demo Clips" section embeds all 5 of Avi's real tracked
                         YouTube videos (titled "Level7 - Output1" through "Output5" on YouTube
                         itself, confirming the numbering) — 3 standard landscape uploads (Clips 1,
                         4, 5: `UWup7HqeD7o`, `aryhtIwIh0s`, `cdDmq56dR7g`) and 2 YouTube Shorts
                         (Clips 2, 3: `9s6Aw3lQFgc`, `X-R83Jnfg38`). Laid out as a `.video-grid`
                         (CSS grid, `align-items: start` so mixed 16:9/9:16 tiles keep their own
                         natural height instead of stretching to match row neighbors) rather than
                         the original stacked-with-captions layout, which Avi found too loose; each
                         tile is a small numbered `.video-num` badge overlaid top-left on the
                         `.video-embed` instead of a separate caption line, landscape tiles plain
                         `.video-embed`, Shorts get the `.video-embed.vertical` modifier
                         (`aspect-ratio: 9/16`). **Sized large (2026-09-22, per Avi: "way bigger" /
                         "don't worry too much about the layout being perfect"):** `.video-grid` is
                         `repeat(2, 1fr)` at up to `max-width: 1100px` (not the usual 720px text
                         column — video needs the extra width, prose doesn't), collapsing to a
                         single full-width column below `760px` viewport width. This intentionally
                         trades the earlier tighter 3-column layout for real watchability; don't
                         re-tighten it back down without being asked again. **Clip 3 is a
                         deliberate anomaly test, not
                         a mistake** — Avi threw a random video of oranges dropping at the tracker
                         to see whether it would find anything in a scene it wasn't built for; it
                         found nothing, which is the correct, honest result (and notably "orange" is
                         genuinely one of COCO's 80 classes, so it wasn't a rigged test — the model
                         still came up empty on real footage, echoing Level 3's aerial-photo lesson).
                         This reasoning is stated up front in the "Demo Clips" `.panel-desc`, before
                         the grid, per Avi's request, and Clip 3's tile carries an amber
                         `.video-anomaly-tag` ("Anomaly test") badge in the top-right corner so it
                         reads as intentional at a glance, not a stray/broken video. If more clips
                         are ever added, keep the grid pattern (and flag any other intentionally
                         off-topic test clip the same way) rather than reverting to a stacked list.
                         Every iframe fires the same `embed_viewed` GA4 event on lazy `onload` that
                         `hp/ai-research`/`hp/p66-example` already use (`embed_name` values
                         `level7_clip_1` through `_5`) — see Analytics below.
                         L8 Video speed estimation + CSV export — Done. Real per-vehicle data
                         tables (`.data-table`) pulled directly from `objectdetect/level8/
                         speed_data1.csv` and `speed_data4.csv` (both copied into
                         `hp/object-detect-level-8/` as real downloadable artifacts via
                         `.download-link`s — they're tiny, a few KB, unlike the videos). The
                         calibration-honesty point is made with REAL data, not just prose: clip 1's
                         speeds are plausible (single digits to low 30s mph), clip 4's are not
                         (one vehicle averaging 157mph, another peaking past 275mph) — same
                         uncalibrated pixel-to-mph formula, no camera calibration in either case.
                         Don't swap in more "flattering" numbers if this section is ever edited;
                         the implausible clip 4 numbers are the whole point. As of 2026-09-22, a
                         "Demo Clips" section (same pattern as Level 7) embeds all 4 of Avi's real
                         YouTube clips, in his given order (`P1r6nl-ANTk`, `NNSnomdiG68`,
                         `P7z4Tpds3x8`, `MFsgUAnEmFs`) — the old `.confirm-box` was removed. Laid
                         out as a 2x2 `.video-grid` — same shared class as Level 7, not a separate
                         modifier (a `.video-grid.pair` variant existed briefly on 2026-09-22 but
                         was removed the same day: its two-class selector had higher specificity
                         than the plain `.video-grid` mobile media query, so `.pair`'s desktop
                         `repeat(2, 1fr)` silently won even under the `max-width: 760px` breakpoint
                         and mobile stayed stuck at 2 cramped columns — caught by literally checking
                         mobile in the browser pane, not just eyeballing desktop. Now both Level 7
                         and Level 8 just use bare `.video-grid`, which is `repeat(2, 1fr)` at up to
                         `1100px` and collapses to one column below 760px, no specificity conflict
                         possible. If a future level needs a different column count, add the
                         variant rule *inside* the same media query it needs to win against, not as
                         a same-specificity-or-lower rule outside it).
                         All 4 initially showed "This video is private" right after embedding —
                         confirmed a YouTube-side visibility setting, not an embed-code bug, by
                         checking directly in the browser pane (which has real network access,
                         unlike this environment's `curl`, which gets blanket-blocked by YouTube's
                         oEmbed endpoint regardless of a video's actual status — don't trust
                         `curl`/oEmbed checks against youtube.com from here, verify in the browser
                         pane instead). Avi set all 4 to Public in YouTube Studio the same day and
                         confirmed via the live production site (not just localhost) that all four
                         now play correctly, titled "Level8 - Output1" through "Output4" matching
                         tile order 1-4.
                         **Terminal output (added 2026-09-22).** Same pattern as Level 7: each of
                         the 4 video tiles gets a compact "Terminal output" block (final summary
                         only) below its embed. Clips 1 and 2's blocks are pasted verbatim from
                         Avi's real captured logs (`objectdetect/level8/traffic1_log.txt`,
                         `traffic2_log.txt`) — `Total vehicles tracked: 46`/`21` matching both the
                         log AND an independent row-count of `speed_data1.csv`/`speed_data2.csv`
                         exactly, a real cross-check, not an assumption. Clips 3 and 4 are
                         different: Avi's `traffic3_log.txt` cuts off mid-run (only "Frame N
                         processed" heartbeats up to frame 360, no summary section ever printed),
                         and no `traffic4_log.txt` exists at all. For those two, the "Total
                         vehicles tracked" / "Vehicles exceeding 10mph threshold" lines were
                         computed directly from `speed_data3.csv`/`speed_data4.csv` (`tail -n +1 |
                         grep -c '^[0-9]'` for the row count, `grep -c ',YES$'` for the
                         over-threshold count) rather than pasted from a captured log — the
                         `Saved annotated video as .../Saved speed data table as ...` lines are a
                         safe, deterministic inference from the same naming pattern verified on
                         clips 1-2, not a guess. Present all 4 in the same `.code-block.terminal`
                         style since the numbers are equally real either way, but if this needs
                         re-verifying later, remember clips 3-4 weren't literal log pastes. Clip
                         4's real numbers (167 tracked, **158 over threshold, 95%**) are strong
                         enough that the calibration-honesty paragraph above the video grid was
                         also updated to cite them directly, against clip 3's 0-of-10 — don't lose
                         that contrast if this section is edited again.
                         L9 Writeup: scaling to the HP ZGX Nano AI Station — Done, no code. A
                         `.spec-table` (Spec/Value rows) of real GB10 specs from hp.com, then a
                         5-point core argument grounded in Level 6-8's actual CPU bottlenecks
                         (Grounding DINO's 30-60s+ runtime, ~2-3fps video tracking) rather than a
                         generic "AI needs GPUs" pitch. As of 2026-09-22, added a `.balance-note`
                         right after the spec table (per ML-engineer review) clarifying that the
                         table's "Up to 1,000 TOPS" figure is an FP4/sparse-precision number, not
                         representative of the FP16/INT8 precision a YOLO-class model would
                         realistically run at — the page no longer implies the pipeline gets a
                         literal 1,000-TOPS speedup; the practical win is framed as the CUDA GPU +
                         TensorRT + unified memory combination replacing a CPU with no CUDA path,
                         not the raw TOPS number. Core Argument point 1 was reworded to match (GB10's
                         CUDA GPU/TensorRT/unified memory removing the model-size ceiling,
                         "independent of the headline TOPS figure," rather than implying GB10's
                         speedup scales with that figure). Note L10's own spec table already states
                         its compute figure correctly ("Up to 20 petaFLOPS FP4," explicitly labeled)
                         — no change was needed there, only on L9.
                         L10 Writeup: scaling to the HP ZGX Fury AI Station — Done, no code. Same
                         `.spec-table` pattern with real GB300 specs, framed as "one engineer's
                         tool becoming shared facility infrastructure" — the natural Nano-to-Fury
                         scaling path, closing with the on-prem/fixed-cost argument that's constant
                         across both.
                         Shared template (all ten pages): eyebrow/h1/dek header with a
                         `.level-status` pill (currently all `.done`/green — `.priority` blue,
                         `.optional` ink-faint, `.goal` amber, and `.pending` ink-faint variants
                         still exist in the CSS but are unused now that every level is filled in;
                         leave them defined in case a future level needs a non-Done status again),
                         an "Approach" `.panel-title`/`.panel-desc`/`.panel-body` writeup, a
                         `.code-block` (dark `#0a0a0f` background, monospace, matches the
                         `.slides-embed`/`.app-embed` dark-iframe visual language used elsewhere
                         under /hp) for real code snippets — plus a `.code-block.terminal` variant
                         (green `#7ee787` text instead of gray, labeled with a small
                         `.output-label` above it reading "Terminal output") for genuinely captured
                         console output on Levels 1-6, see above — `.level-image`/`.image-pair`
                         figures — almost always a "Before" (original, unannotated) paired with an
                         "After" (detection result), each with a genuine, specific figcaption, never
                         a generic "detection result" caption — a `.video-embed` component (same
                         dark iframe pattern; Levels 7 and 8 both use it live in a shared
                         `.video-grid`, sized large per Avi's request — see above), a `.result-list`
                         (dot-bullet, same pattern as hp/30-60-90's `.plan-list`) for iteration
                         histories and built-feature lists, `.balance-note` for the "honest
                         limitation" callouts every level in this project deliberately includes,
                         and — only where something is genuinely still missing (L2's image
                         mismatch, L3's aerial demo image, L7/L8's oversized videos) — a
                         `.confirm-box` with plain prose (no more dashed `.confirm-blank` lines;
                         that pattern was for pure placeholders and no longer fits now that most
                         content is real). All of this CSS is duplicated per page as usual (no
                         shared stylesheet in this repo).
object-detect/          URL: /object-detect and /object-detect/level-1 through -10. Public copy
                         of the /hp Object Detect pages with the main-site sidebar. See "Nav bar
                         consistency" below for how it was made and why it's maintained separately.
games/                  URL: /games. "AI Arcade." Added 2026-09-25. The sidebar's "AI Arcade"
                         link opens it in a NEW TAB. It is a standalone full-screen page with NO
                         site sidebar/top bar (per Avi: "a totally separate page"). The only way
                         back is the pink "EXIT ↩" link in the HUD (to /). Split into
                         games/index.html + games/style.css + games/script.js (not all-inline
                         like other pages). style.css holds everything, with its own `--arc-*`
                         tokens scoped under `.arcade` (dark neon, synthwave grid floor, CRT
                         scanlines, "Press Start 2P" pixel font from Google Fonts). Don't leak
                         `--arc-*` tokens into light-editorial pages. Layout: HUD row ("1P READY",
                         "GAMES: N", EXIT), big "AI ARCADE" title, blinking "SELECT YOUR GAME",
                         then a centered `.game-grid` of `.game-card`s. `.playable` cards are links
                         (hover/focus/arrow-key selection shows a glowing border plus a blinking ▶
                         cursor); one `.locked` dashed "Coming Soon" slot sits after the real games.
                         script.js: twinkling canvas starfield, the Thermostat Panic card's animated
                         dial (temperature creeps up, card shakes and "sweats" at 80°+, then resets),
                         Left/Right + Enter game select (Up/Down deliberately NOT captured so page
                         scrolling still works), and a `game_select` GA4 event (`game_name`) on
                         click. All motion respects prefers-reduced-motion. To add a game: copy the
                         Thermostat `<a class="game-card playable">` block, give it its own art,
                         `href`, and `data-game`, bump the HUD's "GAMES: N", keep the locked slot
                         last, and skin the game itself with the same arcade tokens (see
                         games/thermostat/style.css). Each game lives in its own subfolder.
                         Thermostat Panic (games/thermostat/: index.html,
                         style.css, script.js) is Avi's own plain-JS game, originally hosted at
                         thermostat-panic.surge.sh. Keep the room at 68-72°F for 60s while random
                         events (storm, guest, open door, AC failure) jolt the temperature;
                         overcorrections are counted; top-5 leaderboard saved in localStorage.
                         It has no site sidebar. As of 2026-09-25 it's restyled with the arcade skin
                         (games/thermostat/style.css: same `--arc-*` tokens, pixel font, grid floor,
                         scanlines, glowing cyan gauge tube, round blue −/red + arcade buttons,
                         yellow Start button, shaking pink event pop-ups, "High Scores" panel).
                         script.js gameplay was NOT changed; keep #gauge-container's 300px content
                         height (script.js GAUGE_HEIGHT). Integration edits to its markup: the
                         standard GA snippet +
                         self-exclusion in its <head>, a viewport meta, and a "← AI Arcade" link
                         (#back-to-games) back to /games, the pixel-font link, "High Scores" heading. Its leftover CNAME, README.md (has
                         Avi's NetID) and screenshot*.png (show his browser bookmarks) are
                         gitignored, not published. The hub card's dial uses the game's real
                         50-90°F range, and its tagline describes the real rules.
agents/index.html       URL: /agents — "Cleanie's Homebase." Added 2026-09-19. A standalone,
                         whimsical visual — NOT part of the light-editorial system or the /hp
                         sidebar, its own one-off "video-game screenshot" design system. Not
                         linked from the main nav (like tracker.html) — direct-URL-only, purely
                         personal/fun rather than portfolio content. Renders an isometric
                         RTS-style scene (StarCraft-esque camera angle, game HUD chrome —
                         nameplate with a health bar, corner brackets, minimap) of "Cleanie," a
                         LOTR-flavored armored cleanup golem (representing the real
                         CleanupComputer project) standing on a grassy plateau beside a
                         glowing-rune stone monolith (stands in for "the computer" it cleans).
                         Fog-of-war darkens the map's edges deliberately, so there's visual room
                         for more agents later WITHOUT any literal placeholder plots/islands in
                         the scene itself — Avi explicitly asked for no placeholders, only
                         Cleanie. Design tokens (all scoped to this page only, do not reuse
                         elsewhere): --sky-top/--sky-mid/--sky-horizon (stormy dusk gradient),
                         --grass/--grass-light/--grass-dark, --stone/--stone-light/--stone-dark,
                         --iron/--iron-light/--iron-dark (Cleanie's armor), --rune/--rune-dark
                         (glowing green magic-tech accent — used for the monolith's screen/cracks,
                         Cleanie's visor and chest sigil, and HUD status bar), --gold (HUD corner
                         brackets, belt buckle), --cloak/--cloak-dark, --leather, --wood-dark (the
                         hammer-mop haft). Fonts: Cinzel (engraved fantasy serif, nameplate/caption
                         heading) + Rajdhani (condensed HUD/UI sans) — different from every other
                         page's font stack in this repo, intentional. Single-theme by design (a
                         fixed in-game screenshot look, not meant to adapt to light mode) — do not
                         add a light-mode variant. Scene is hand-drawn inline SVG (viewBox 1280x720,
                         16:9 to read as a real game screenshot), no canvas/WebGL, no JS beyond
                         none currently (fully static). Carries the standard GA4 snippet + self-
                         exclusion block per the Analytics section below, but WITHOUT the
                         `content_group: 'HP Portfolio'` param since it isn't under hp/. This page
                         is explicitly a living/expanding piece — Avi plans to add more agents
                         (each presumably its own unit + plot on the same map) later; when that
                         happens, keep the same iso-plateau/HUD visual language and fog-of-war
                         framing rather than introducing a new visual system, and update this
                         entry plus README.md's page table together, same as any other new page.
texans/index.html       URL: /texans. Added 2026-10-17. "What makes an explosive play?" showcase of Avi's
                         Texans Analytics Mentorship Project (Team A, Oct 2025, 2024 Texans-provided play data).
                         Light-editorial page WITH the main-site sidebar (like /object-detect; changed 2026-10-17 per
                         Avi, it used to be standalone in a new tab): Sports > Houston Texans and the homepage card's
                         "View Details" open it in the SAME tab, and on it the Sports heading + Houston Texans link
                         are highlighted. Its sidebar/top bar come from scripts/build_sidebar.py (page key "texans").
                         Content comes ONLY from the team's Drive folder: the final deck ExplosivePlays_TeamA.pptx and
                         the "Project Definitions" doc. Both bar charts are plain HTML drawn from DRIVE_END / BY_TEAM
                         arrays at the bottom of the file, transcribed from the team's Power BI PNGs; both sum to 600
                         plays (313 TD = 52%, 313+133 = 446 = 74% scoring, HOU 15 = 26th, matching the deck). Don't
                         add numbers that aren't in those sources. Teammates are not named (private individuals;
                         ask Avi first). PHOTOS (redesigned 2026-10-17 per Avi: the big captioned
                         gallery was "WAY too big" and captions "corny"; he wants to reach the model with less
                         scrolling): NO captions, NO separate photo section. Photos are small fixed-height
                         object-fit crops (`.photo` buttons, plain HTML) woven between sections: opening.jpg beside
                         the header (`.header-grid`), a `.photo-row.three` (presenting, explaining, team-a) at the end
                         of "Why they matter", and a `.photo-row.mixed` (field-group wide + fun-field, fun-nrg,
                         fun-andre-johnson) at the end of "Our recommendations". Tapping one opens a `<dialog>`
                         lightbox at full size. Keep rows short (190-220px desktop); tune crops with object-position.
                         Alt text stays (accessibility). fun-nrg.jpg has a stranger's license plate BLURRED: keep it.
                         Team A photo = Prof. John Tobias (Strength in Numbers founder) far left, verified against
                         his faculty photo. New photos: resize with Pillow (~1400-1600px, JPEG ~78, no EXIF), blur
                         strangers' private details, add as another `.photo` in a row.
                         Resize big photos (sips, ~1600px wide, JPEG ~80%) before committing.
clutch/index.html       URL: /clutch. Added 2026-10-17 as an MVP, same format and sidebar as /texans (copied
                         from texans/index.html; page key "clutch" in scripts/build_sidebar.py, Sports > Clutch Sports
                         Data opens it in the same tab). Avi's sports analytics company (co-founder & CEO, 2020-2025).
                         Sources: the shared "Clutch Sports Data" Drive folder: CSD_PokatokPitchDeck.pptx (Apr 2022,
                         marked "Proprietary and Confidential"), CSD_Overview.pptx, the 2020-21 UH project list, the
                         Baylor folder. PUBLIC-SAFE ONLY (Avi didn't choose, so the safe default): no pricing, no
                         investor/VC material, no incorporation/EIN/equity docs, no leads list, no co-founder names,
                         no Stanford or other prospect names. Clients named: Houston and Baylor men's basketball
                         (already public on the site). The "1 national championship, 2 Final Fours, 3 Elite Eights"
                         stat is from the pitch deck's traction slide; Avi hasn't confirmed it for public use yet.
                         No photos yet. Avi wants to keep adding to it and review suggestions together.
                         VISUAL PASS (2026-10-17, Avi: "make this way more visual"), all plain HTML/CSS/inline SVG:
                         Final Four callout (Houston and Baylor, both clients, met in the 2021 national semifinal;
                         Baylor won the title; public facts), a 4-step data pipeline diagram (.flow), "A season of
                         scouting reports" timeline (.season: 13 opponent reports for Houston 2020-21, names/dates
                         taken from the PDF file names in the Drive's "2020-21 UH Reports" folder, ending at the Final
                         Four, "Houston's first since 1984"), and "Inside a scouting report" (.anatomy: the 27-page
                         report's sections from its table of contents, abstract glyphs, NO real data). The headline
                         stats now use those checkable facts; the pitch deck's "1 title, 2 Final Fours, 3 Elite
                         Eights" claim was dropped. NEVER publish the reports' contents: per-player Houston
                         practice/rebounding numbers are the client's internal data, and play/shot-type tables are
                         licensed Synergy data. Stacking breakpoints are 900px (pipeline/timeline) because the
                         sidebar takes 248px. A second project, "2022 NBA Draft Prospects" (Drive folder with Shot
                         Charts and Data Management subfolders), is meant to go on this same page, but its files
                         weren't visible to the Drive connector; waiting on Avi.
                         OPEN (2026-10-17): Avi shared ~/Downloads/Baylor_TexasTech_OpponentScoutingReport.pdf (34 pp,
                         03/11/2022), ~/Downloads/Stanford_Stanford_SelfScoutingReport.pdf (5 pp, 02/24/2022) and a
                         Data Studio "Chattanooga Report (03/03/2022)" self-scout (publicly viewable, but its charts
                         now error: "Credential settings are incorrect", so don't link it). Rendering report pages
                         into the repo was BLOCKED by the permission classifier (client deliverables: licensed Synergy
                         data, player headshots, school logos). Nothing from these files is on the page yet. Ask Avi
                         before publishing any page image, and before naming Stanford/Chattanooga as clients.
signspark/               URL: /signspark. Added 2026-10-18 (files supplied by Avi, published as-is). "SignSparK
                         Showcase": a standalone page (no site sidebar, own design tokens) where visitors pick an English
                         sentence and compare real ASL signing (left) with signing generated by the SignSparK model
                         (right), both rendered on an SMPL-X 3D figure. Avi ran the model on Google Colab (How2Sign test
                         split). index.html fetches manifest.json (fps + clips: id, video, text, frames) and plays the 3
                         viz_*.mp4 files beside it; if the fetch fails it shows built-in example sentences and lets you
                         load a folder locally. Keep the footer credits: SignSparK by Low et al., ECCV 2026 (paper
                         arxiv.org/abs/2603.10446, code github.com/JianHe0628/SignSparK, Apache-2.0); How2Sign data is
                         CC BY-NC 4.0, so this stays a non-commercial demo. Linked from the sidebar's Other Research
                         category, opening in a new tab ("for now", per Avi). To add clips: drop new viz_*.mp4 files in
                         and add their entries to manifest.json.
imdb/                   URL: /imdb. Added 2026-12-20. "Avi's Ratings": standalone dark page (own tokens, Inter +
                         Instrument Serif, no site sidebar, unlinked from nav like /kalshi). Two collections behind a
                         toggle: "I've watched" (imdb/ratings.csv, IMDb's ratings export) and "Want to watch"
                         (imdb/watchlist.csv, IMDb's watchlist export, minus anything already rated, video games and
                         music videos dropped). Watchlist cards show "~7.4", a predicted rating: IMDb score + 0.6 x my
                         average (me - IMDb) gap across its genres + 0.4 x the gap for its type, each gap shrunk toward my
                         overall gap (k=3). Label it a guess, never a rating. Sections: hero poster wall + stats, 9s and
                         10s strip, taste panels (rating bars, genre averages, biggest gaps vs IMDb, per-month "When I
                         watched" bars; all click through to filters), the explorer, "Up next: 2027 goals".
                         WATCH NEXT + MODEL (2026-12-20, Avi: "create a machine learning methodology to predict what i should
                         watch next given the services i have"): scripts/imdb_model.py (pure Python, no numpy) runs inside
                         imdb_build.py and writes want[].pred / why (top pushes from IMDb, "+0.2 text") / like ([title,
                         rating] of the most similar 8+), plus data.json "model" (CV results vs baselines, blend, penalty).
                         Model = IMDb score + blend of (a) ridge regression on my gap from IMDb (genres, type, length,
                         decade, log votes, IMDb x doc/series) and (b) 7 nearest rated titles' gaps. Penalty/blend tuned
                         on CV seeds 1000+, scored on seeds 2000+ (5 folds x 8 repeats). As of 2026-12-20 it barely beats
                         "IMDb + my usual gap" (MAE 0.70 vs 0.71, top-quarter 8+ hit rate 88% vs 86%); the page says so
                         plainly, keep that honesty. The JS genre-gap predict() is only a fallback when data.json has no
                         pred. #picks section ("Watch next", nav + phone tab "Next"): top 12 watchlist titles on the chosen
                         service (#pickBar: My services default, each service, Free, Anywhere), with reasons, "Most like"
                         and a "How the picks work" <details> with the CV table.
                         SERVICE BUTTONS (2026-12-20, Avi asked for clickable streaming buttons on Want to watch): #svcBar sits
                         above the results on every screen size, both modes: Everything, My services, Netflix, Prime Video,
                         Apple TV, YouTube (incl. Premium), Samsung TV Plus, Free with ads, brand-colored, with live counts,
                         toggling state.svc (same as the chip row). #svcBarNote says when lookups are still pending.
                         EXPLORER: search, type (Movies/Series/Docs/Specials; group "Doc" = Documentary genre), 16 sorts,
                         released (decade/year), watched/added (year/month), length, IMDb score, me vs IMDb, where to
                         watch (On my services, Free, each service, rent/buy only, not streaming), rating chips, genre
                         chips (any/all), with live counts. Views: Posters, Diary (by month), Tiers (by rating), Decades
                         and Genres (horizontal shelves), Table (click headers to sort). Every filter/view is in the
                         query string (?mode=want&view=table&svc=mine...), so links are shareable. "Surprise me" picks
                         a 7.5+ title from the current filter. Grid/diary/table render in pages ("Show more").
                         DATA: scripts/imdb_build.py -> imdb/data.json ({titles, want, streaming_checked}). Posters from
                         IMDb's public suggestion endpoint (v2.sg.media-imdb.com, cached in data.json, JustWatch poster
                         as fallback). Streaming (US) from JustWatch's public GraphQL (apis.justwatch.com, no key),
                         matched by IMDb id (else exact title + year within 1): where = [[service, "sub"|"free", url]],
                         buy = rent/buy exists, jw = JustWatch path. Service names are normalized in clean_service();
                         MY_SERVICES in the page (Netflix, Prime Video, Apple TV, YouTube, YouTube Premium, Samsung TV
                         Plus) drives "On my services". NEW EXPORTS (Avi, 2026-12-20: "i want to just drop it in here and you sort it and update"): Avi
                         drops IMDb export files in the Claude project chat, never on GitHub himself. The thread copies
                         them as-is (any name, .csv or .zip) into imdb/inbox/, commits and pushes; scripts/imdb_inbox.py sorts
                         them by header (Position = watchlist, Your Rating = ratings) into imdb/ratings.csv /
                         watchlist.csv and empties the folder (README.md stays), then the build runs. JustWatch
                         rate-limits (429 after ~100 quick calls): the build waits 1s per title and backs off on 429.
                         where entries are [service, kind] only, no deep links (they held store UUIDs that trip
                         the repo's security scan). Add-on channels ("Apple TV Amazon Channel") merge into the base
                         service in clean_service(). The Claude cloud sandbox can't reach either host, so
                         .github/workflows/imdb.yml runs the build on push of the CSVs/script, weekly (Mon 09:41 UTC) to
                         refresh availability, and on demand, then commits data.json. --offline rebuilds without network
                         and keeps the last known posters/availability. If every JustWatch call fails it keeps the old
                         availability. imdb/goals.json is hand-kept (goals, services, the "Watch Goals 2027" Claude Doc
                         list); items matching a title in data.json use its live availability instead of the hand marks.
                         PHONES (<=760px, 2026-12-20 per Avi "looks terrible on mobile"): posters come first. The toolbar
                         becomes a slide-up bottom sheet (#sheet, "Filters & layout", sticky "Show N titles" footer),
                         opened from a sticky compact bar (#mbar: search #qm synced with #q + "Filters" button with an
                         active-filter count). App-style bottom tab bar (.tabbar: Watched, Want, Surprise, Taste, Goals).
                         Stats scroll sideways, 2-column poster grid, no hover overlays. Test phones with Playwright
                         at 390x844 (is_mobile) using the system Chrome, since plain headless screenshots can't open
                         the sheet.
hp-pmm-worksheet.html    Thin meta-refresh redirect stub → /hp (old pre-2026-08-22 URL, kept so
                         any existing links don't 404).
zgx-nano-case-study.html Thin meta-refresh redirect stub → /hp/case-study (old pre-2026-08-22
                         URL, kept so any existing links don't 404).
README.md               Human-facing docs
CLAUDE.md               This file
```

## Design system — DO NOT change without being asked

**Two design systems now coexist in this repo, split by page.** Don't mix their tokens.

### Light-editorial system (`index.html`, `projects.html`, and every page under `hp/`)

As of 2026-08-21, `index.html` and `projects.html` were redesigned to match `hp/case-study/index.html`'s (formerly `zgx-nano-case-study.html`) clean, light, editorial look, at the user's explicit request — all original wording/content was preserved, only the visual system changed. As of 2026-08-23, `hp/index.html` (the worksheet) was converted to the same tokens too — every page under `hp/` now shares this system, not just three of the five. `hp/case-study/index.html` remains the source of truth for these tokens:

```css
--bg: #ffffff;
--ink: #191919;
--ink-soft: #3d3d3d;
--ink-faint: #767676;
--line: #e5e5e5;
--blue: #1967b1;
```

Font stack: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`

Shared conventions across these pages:
- Flat, thin-bordered nav (`border-bottom: 1px solid var(--line)`) — black wordmark logo, uppercase nav links in `--ink-faint`, black underline "active" state, solid black "Download Resume" pill button (`index.html`/`projects.html` only — the `hp/` pages use the persistent left sidebar instead, see below)
- No background animation, no gradients, no glow/blur effects — plain white background throughout
- Page header pattern: optional `.eyebrow` (small uppercase label, `--ink-faint`, 13px, letter-spacing 0.04em), bold black `h1`, `.dek` subtitle in `--ink-faint` (15.5-16px)
- Section pattern: `.panel-title` (bold black `h2`-equivalent) + `.panel-desc` (faint subtitle with a bottom border divider)
- Content is flat divided lists (`.fitem` — `border-top: 1px solid var(--line)` between entries), not boxed/shadowed cards — this is the key visual difference from the dark system below. `hp/index.html`'s table follows the same instinct: no zebra-striped row backgrounds, just `border-bottom: 1px solid var(--line)` between rows. **Exception:** `hp/use-cases/index.html`'s `.example-card` boxes (added 2026-08-23, per Avi's explicit request) — bordered, rounded, white/light-gray cards for each "Avi's review"/"HP's claim" block. This is a deliberate one-off, not a precedent for adding cards elsewhere in the light-editorial system.
- Small pill tags (`.tag-co`, `.chip`) for categories/tech stacks: subtle border, no fill or a very light `#fafafa` fill, never a colored gradient

If asked to add a new page or extend `index.html`/`projects.html`, copy tokens and conventions from `hp/case-study/index.html` or these two pages — not from `tracker.html`.

## The `/hp` section (`hp/`)

As of 2026-08-22, every page under `hp/` (`index.html`, `case-study/index.html`, `use-cases/index.html`, `youtube/index.html`, `ai-research/index.html`, `p66-example/index.html` as of 2026-08-23, `30-60-90/index.html` as of 2026-08-27, and `object-detect-summary/index.html` plus `object-detect-level-1/index.html` through `object-detect-level-10/index.html` (ten levels, expanded from six on 2026-09-21) as of 2026-09-20 — eighteen pages total) shares one persistent left sidebar nav (`.hp-shell` / `.hp-sidenav` / `.hp-main` etc. — the CSS block is duplicated verbatim into each page's `<style>`, since there's no build step to share it from one file). This sidebar is deliberately its own design layer, sitting *outside* the light-editorial system every `/hp` page's content area now uses (see above): a dark (`#14161b`) fixed-left sidebar (220px, tightened from 232px on 2026-09-21 — see below) with the HP brand blue (`#0096D6`, defined as `--hp-blue` in every `/hp` page's own `:root` as of 2026-08-26, and always referenced as `var(--hp-blue, #0096D6)` with the hardcoded fallback kept for safety) as the active-link/accent color. This is the only place `--hp-blue` is used — the content area of every `/hp` page uses `--blue` (#1967b1) like `index.html`/`projects.html` instead; `hp/youtube/index.html` briefly leaked `--hp-blue` into its content-area "now playing"/"Featured" styling and was fixed back to `--blue` on 2026-08-26 to keep this rule true everywhere. The main link list, in order, all flat/same-level (six total): "Home - Job Fit" (`/hp` — relabeled from plain "Home" on 2026-08-23 so the sidebar itself hints at what that page is), ZGX Nano Case Study (`/hp/case-study`), Use Cases (`/hp/use-cases`), Youtube (`/hp/youtube`), AI Research (`/hp/ai-research`), P66 Example (`/hp/p66-example`). Below that flat list sit two more visually separated groups, each a `.hp-nav-section` div (top border + `.hp-nav-section-label` uppercase label, both dark-sidebar-only styles, no `--blue`/`--hp-blue` conflict since they're just gray) wrapping its own nav. "Object Detect" (`.hp-nav-section-label` "Object Detect", added 2026-09-20) comes first: "Summary" as a normal `.hp-nav-link` and Levels 1-10 as a compact 5-column numbered grid (see below), not eleven stacked links. Started at six levels on 2026-09-20, expanded to ten on 2026-09-21 — Levels 7-10 are pure `.panel-empty`/`.empty-tag` placeholders (same "Content Coming Soon" pattern the whole section started from) with a neutral `.level-status.pending` "TBD" pill, since Avi hasn't defined what those levels are yet; don't invent content for them. "Post Interview" (added 2026-08-27, one link: "30/60/90 Plan", `/hp/30-60-90`) comes second, now at the bottom of the whole sidebar. **This order was deliberately flipped on 2026-09-22** — Post Interview was added first chronologically and originally sat above Object Detect, but Avi asked to put Object Detect above Post Interview with Post Interview at the very bottom; don't revert to chronological/add order without being asked again. **That 2026-09-22 fix only reached the 8 hand-maintained `/hp` pages — the 10 `object-detect-level-*` pages (generated from `build_levels.py`) still had the two `.hp-nav-section` blocks in the old Post-Interview-first order, since the generator script's own template wasn't updated at the time.** Caught and fixed on 2026-09-22 (later the same day) by swapping the two blocks in `build_levels.py`'s page template and regenerating all 10 levels — verified by grepping `hp-nav-section-label` order across all 18 `/hp` pages afterward. Lesson: a nav-order (or any shared-chrome) change to `/hp` pages must be applied to `build_levels.py`'s template too, not just the 8 hand-edited files, or the next regeneration silently reverts it. Each group is its own `.hp-nav-section` block, not nested inside one another. If Avi asks for more pages within an existing group (post-interview or object-detect), add them as more links inside that group's own `.hp-nav-section` block, not as new top-level flat items or a new group; only start a new `.hp-nav-section` when he explicitly asks for a new, differently-named group — and ask where it should sit relative to the existing two rather than assuming it goes at the bottom. Copy the `.hp-nav-section`/`.hp-nav-section-label` CSS (added right after `.hp-nav-link.active` in every page's shared nav CSS block) and the section HTML (right before `</aside>`, Object Detect block first then Post Interview block) to all eighteen pages together, same as any other nav change. Deliberately **no** link back to the main site (`/`) — Avi removed it on 2026-08-22 so the sidebar doesn't distract a reader who's evaluating this HP-specific material. Don't re-add one unless he asks.

Every `/hp` page's `.wrap` uses the same `max-width: 1180px; margin: 0 auto; padding: 0 24px;` as of 2026-08-23 (matching `index.html`/`projects.html`) — before that, the four pages had drifted to three different widths (1100px, 1180px, 900px) as they were built one at a time. `h1` is `32px` / `line-height: 1.15` and `.dek` is `15.5px` / `max-width: 620px` on every `/hp` page too, for the same reason. `hp/use-cases/index.html`'s prose content is wrapped in a `.panel-body { max-width: 780px; }` div (matching `hp/case-study/index.html`'s existing convention) so its paragraphs don't stretch edge-to-edge now that `.wrap` is wider — the `industry-nav` chip grid and `balance-note` are inside that same wrapper. If you touch any `/hp` page's header typography or `.wrap`, check the other seventeen match.

**Tightened spacing (2026-09-21).** Avi asked for the sidebar to fit all 10 Object Detect levels without scrolling, so the whole nav got denser: `.hp-sidenav` padding `26px 18px` → `18px 14px`, width `232px` → `220px` (and `.hp-main`'s `margin-left` to match); `.hp-sidenav-head` margin-bottom `26px` → `14px`; `.hp-brand` `14.5px` → `13px`; `.hp-sidenav-links` gap `2px` → `1px`; `.hp-nav-link` padding `10px 12px` → `5px 8px` and font-size `13px` → `12px`; `.hp-nav-section` margin-top/padding-top `20px`/`16px` → `10px`/`8px`; `.hp-nav-section-label` margin-bottom `8px` → `4px`. On top of that, the Object Detect group's 10 level links no longer stack one-per-line — they're a `.hp-level-grid` (`display: grid; grid-template-columns: repeat(5, 1fr); gap: 3px`) of `.hp-level-link` cells showing just the number (`1`–`10`, with a `title="Level N"` tooltip for the number-only label), styled like `.hp-nav-link` but centered and smaller (`11px`, `5px 0` padding). "Summary" stays a normal full-width `.hp-nav-link` above the grid, in its own `<nav class="hp-sidenav-links">`, with the grid as a second `<nav class="hp-level-grid">` in the same `.hp-nav-section`. This grid pattern is specific to the Object Detect section (any group with many similarly-short items could reuse it) — the flat top-level list and "Post Interview" still use plain stacked `.hp-nav-link`s. All of this CSS/HTML is duplicated verbatim across all eighteen pages as usual; if you add an eleventh Object Detect level, extend the grid (still 5 columns, now 3 rows) rather than reverting to a stacked list.

Mobile (`max-width: 880px`): the sidebar becomes an off-canvas drawer (`transform: translateX(-100%)` by default, `.open` slides it in), triggered by a sticky "Menu" hamburger button (`#hpNavOpen`) that appears at the top of `.hp-main`, with a dark scrim (`#hpNavScrim`) behind it and a close button (`#hpNavClose`) in the drawer header. The toggle JS is a small inline `<script>` block at the end of each page's `<body>`, using those three element IDs plus `#hpSidenav` — keep the IDs consistent if you copy this block to a new `/hp` page.

If you add another `/hp` page to the main flat list, copy the entire `.hp-shell`/`.hp-sidenav`/etc. CSS block and the matching HTML structure + toggle `<script>` from `hp/ai-research/index.html` or `hp/p66-example/index.html` (the simplest pages), add a new `<a class="hp-nav-link">` row to the flat nav list on **all** `/hp` pages (including the new one, marked `active`), and use an absolute path (`/hp/whatever`) for its URL and for any cross-page links, since these pages live at different folder depths. If instead it belongs inside an existing group ("Post Interview" or "Object Detect"), add it inside that group's `.hp-nav-section` block instead (see above) — same rule about absolute paths and updating all eighteen pages' nav together.

Since GitHub Pages serves a directory's `index.html` for both `/hp` and `/hp/` (no Jekyll pretty-permalink magic needed), every `/hp` page is a folder (`hp/case-study/index.html`, not `hp/case-study.html`) so its clean URL works. The old root-level `hp-pmm-worksheet.html` and `zgx-nano-case-study.html` are now thin `<meta http-equiv="refresh">` redirect stubs pointing at `/hp` and `/hp/case-study` respectively — update those stubs' targets if a `/hp` page's URL ever changes again.

### `/hp/youtube`'s video list is manually maintained, not live-synced

`hp/youtube/videos.json` is a plain hand-maintained array — it is **not** kept in sync with the real Youtube playlist automatically. This was a deliberate tradeoff, not an oversight: a client-side `fetch()` of Youtube's own playlist RSS feed (`https://www.youtube.com/feeds/videos.xml?playlist_id=...`) is blocked by CORS from a page hosted on `avikravi.github.io` (tested directly — `fetch` throws `Failed to fetch`), and the only way to enumerate a playlist's contents live from the browser is the Youtube Data API v3, which needs an API key. A referrer-restricted key is a common pattern for static sites but adds setup (Google Cloud project, quota risk if the key leaks) that wasn't worth it for a two-video personal playlist. So: when Avi says he's added a video to the playlist, fetch its title (`WebFetch` on the playlist's RSS feed URL works fine for reading, just not for a same-origin browser `fetch()`) and append a `{ "id": "...", "title": "..." }` entry to `hp/youtube/videos.json` yourself, in playlist order. Thumbnails need no maintenance — they're pulled live from Youtube's public `https://img.youtube.com/vi/{id}/hqdefault.jpg`, which works for any public video ID with no key.

### Neon dark system (`tracker.html` only)

`tracker.html` was intentionally left on the original dark neon design when `index.html`/`projects.html` were converted (2026-08-21) — its interactive UI (stats grid, status columns, filter chips, the resume-tailoring tool) would need separate rework to restyle safely, and it's unlinked from nav anyway. Preserve these tokens exactly when editing `tracker.html`:

```css
--neon-pink: #ff006e;
--neon-blue: #00f5ff;
--neon-purple: #8b5cf6;
--hot-pink: #ff0080;
--electric-blue: #0066ff;
--bg-dark: #0a0a0f;
--bg-surface: #1a1a2e;
--text: #ffffff;
--text-dim: #a8b2d1;
```

Font stack: `-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', monospace`

Conventions: fixed nav bar with blurred background, gradient logo text ("AR"), uppercase nav links, pink "active" state, gradient "Download Resume" button; animated grid background (`body::before`) + radial gradient overlay (`body::after`); gradient `h2` (pink → blue) section headers; cards with `rgba(26,26,46,0.6)` background, 2px low-opacity-accent border, `border-radius: 16px`, `backdrop-filter: blur(10px)`.

### Nav bar consistency (now split by design system)

**Sidebar v8 (2026-10-18, per Avi: "the menu is getting crowded") — CURRENT, layered on v7 below.** Each category is
a `<details class="side-cat" name="side-cats">` dropdown with a `<summary class="side-cat-head">` (icon, name, chevron
`.side-chev` that flips when open). ONLY the category holding the current page renders `open` (and `.current`, black);
on Home every category is closed. The shared `name` makes them an exclusive accordion (opening one closes the
others, native browser behavior, no JS). A `.side-divider` line separates Home from the categories. Sidebar width is
now 260px (`.site-main` margin 260px), icon gap 8px, chevron 14px, and open headings stay weight 500, all so
"Robotics & Manufacturing" fits on one line: don't add a count badge or bold the open heading without re-measuring.
Item counts were tried and dropped as clutter. Still generated by scripts/build_sidebar.py on all 15 pages.
Object Detect stays a PLAIN LINK to /object-detect; its 1-10 level buttons show only on Object Detect pages (`.in-od`),
i.e. only after the user clicks Object Detect. The /object-detect page heading and tab title read "Object Detect" (renamed from "Summary" 2026-10-18). A nested Object Detect dropdown with a "Summary" link was tried on
2026-10-18 and rejected by Avi ("I don't want a separate summary page"); don't bring it back. Closed categories are
also hidden with an explicit `.side-cat:not([open]) > .side-sub { display: none; }` as a safety net.

**Sidebar v7 (2026-10-17, per Avi) — CURRENT, overrides v6 and older below.** "Projects" is gone; the menu is
Home, then CATEGORY groups (Avi will keep adding categories/items). Rule from Avi for the nav and the whole site:
optimal, clean, modern, very legible, intuitive. Generated by `scripts/build_sidebar.py` (tracked in the repo now,
run `python3 scripts/build_sidebar.py .` from the root; it is idempotent and rewrites the sidebar CSS block, the
`<aside>`, the `.top-bar` and the phone-drawer `<script>` on all 15 pages: the 13 below plus
texans/index.html and clutch/index.html). To change the menu, edit its CATEGORIES
list and rerun; never hand-edit 13 pages. Current menu:
Home · Robotics & Manufacturing (Object Detect + level grid, Robotic Surgery ↗) · Sports (Kalshi ↗, Houston Texans
`/texans` (same tab, has the sidebar), Clutch Sports Data -> `/clutch` (same tab, has the sidebar), muvve ↗ https://muvve.com/) ·
Gaming (AI Arcade ↗ `/games`) · Construction (TaskTag ↗ https://tasktag.com/, new tab) · Oil & Gas (Corrosion Pipeline ↗
https://p66-vessel-integrity.vercel.app) · Other Research (added 2026-10-18: SignSpark ↗ `/signspark`, new tab, flask icon). `id`s `houston-texans`/`tasktag` (index.html; `tasktag` is no longer used by the menu) and `muvve` (projects.html, no longer used by the menu)
were added for these links; `:target` gets scroll-margin so cards don't land under the sticky phone bar.
Design (v7; v8 makes it 260px): 248px, `#fafafa`, icons only on Home and category headings (robot, trophy, gamepad, hard hat, droplet).
Category headings are `.side-cat-head` labels (14px, 600, `--ink`, NOT links, no hover); items are `.side-sub-link`
(13.5px, `--ink-soft`) under a thin guide line. Active = white selected-tab look; on Object Detect pages the
Robotics heading and Object Detect link turn black (`.current`) and the level grid shows (`.in-od`); the level
grid is hidden on every other page, desktop too. Phones (<760px): the sidebar is an off-canvas drawer
(`#siteSide`, `.open`), opened by a "Menu" button (`#siteSideOpen`) in a sticky top bar beside Download Resume,
closed by `#siteSideClose`, the scrim (`#siteSideScrim`), Esc, or tapping any link; closed drawer is
`visibility: hidden` so it's out of the tab order. projects.html is no longer linked from the menu (still live).

**Sidebar v6 (2026-10-11, per Avi) — current Projects order, overrides v5/v4:** under Projects: **Object Detect** (+ its 1-10 level grid directly under it), **Robotic Surgery ↗**, **AI Arcade ↗**, **Kalshi ↗** (`/kalshi`, `target="_blank" rel="noopener"`, same `.side-ext` arrow). Clutch Sports Data was dropped from the menu (its card and `#clutch-sports-data` anchor on projects.html remain). Styling unchanged from v3/v4. The v5 generator script no longer exists; this change was a scripted reorder of the existing `<nav class="side-sub">` markup on all 13 pages, then verified identical (1 unique menu after stripping active classes).

**Sidebar v5 (2026-09-25, per Avi) — current order, overrides v4's order below:** only two main items, **Home** and **Projects**, as peers (no divider between them anymore; `.side-group` is just `margin-top: 2px`). AI Arcade moved from the main list into the Projects list, so the indented projects are now: Robotic Surgery ↗, Object Detect (+ level grid), **AI Arcade ↗** (still `/games` in a new tab), Clutch Sports Data. Generator: `sidebar_v5.py` in the session scratchpad (not tracked). Rebuild a script like it rather than editing 13 pages by hand.

**Sidebar v4 — current structure (2026-09-25, per Avi; v3's visual style below still applies unless noted).** Order: brand, then Home, AI Arcade (↗, new tab), then a separate `.side-group` "Projects" section (divider above it). "Projects" (`.side-group-head`, links to `/projects.html`) is a main-size item. Indented under it (`.side-sub`, left guide line) are the individual projects, in this order: **Robotic Surgery** (external, new tab, ↗, to `avikravi.github.io/surgical-robotics-tissue-sim/dataset_viewer.html`, since there's no main-site page for it yet), **Object Detect** (`/object-detect`, with the 1-10 level-button grid directly under it; there's no separate "Summary" link anymore, since Object Detect itself is the summary), **Clutch Sports Data** (`/projects.html#clutch-sports-data`, an `id` added to that card on projects.html). The brand no longer has the headshot (Avi: two photos on the homepage looked strange, and the photo belongs on the homepage), and the role line reads "AI/ML Engineer". Active states: Home/Projects get the white selected-tab look; on Object Detect pages the Object Detect sub-link gets it on the summary, the level button goes black on level pages, and "Projects" turns black (`.current`). To add a project: add a `.side-sub-link` inside `.side-sub` on all 13 pages via the generator script. Mobile: rows are Home / AI Arcade / Projects, then the project links, then the level row (only shown on Object Detect pages, via `.site-side.in-od`).

**Sidebar v3 — current design (2026-09-25, per Avi: v2 was "boring" and "not obvious what to click," wanted clean, modern, "not AI-looking," consistent with the site).** 232px wide, `#fafafa` background with a `--line` right border (so it reads as its own panel against the white page). Top: `.side-brand` = round headshot (`/headshot.jpg`) + "Avi Ravishankar" + "Data Scientist · PM", linking home, with a divider under it (replaces the old "AR" wordmark). Main links are sentence-case 14px `--ink-soft` text, each with a simple 18px line-icon SVG (`.side-icon`: house, 2x2 grid, gamepad, viewfinder); hover = `#efefef` fill; active = white "selected tab" (`#fff` + 1px `--line` ring + faint shadow, bold, black icon). AI Arcade has a small ↗ `.side-ext` arrow since it opens in a new tab. Object Detect's sub-items sit in an indented `.side-sub` (left guide line): a 13px "Summary" `.side-sub-link`, a tiny "LEVELS" `.side-sub-label`, then the 1-10 grid as bordered white 28px buttons (hover = black border, active = solid black). On OD pages the "Object Detect" main link gets `.active` too. Deliberately no gradients, glows, emoji, or colored accents; black/white/gray only, plus `--blue` for keyboard focus rings. Mobile (<760px): stacks as a top header: brand row, then the four links in one row (icons and ↗ hidden so they fit), then Summary + a 10-column level row. Same block on all 13 sidebar pages; regenerate it with one script, not by hand. The v2 notes below are history.

**Sidebar v2 (2026-09-25, later the same day, per Avi) — this is the current state, superseding the details in the next two paragraphs where they conflict:** main links are **Home, Projects, AI Arcade, Object Detect** (renamed from "AI Projects"/"Games"). "AI Arcade" links to `/games` with `target="_blank" rel="noopener"`, so the arcade opens in a new tab as its own standalone page. "Object Detect" is now a main-size link (to `/object-detect`, shown in black via `.current` on any object-detect page) instead of a small section label. Under it, an indented `.side-sub` block (thin left border) holds a smaller "Summary" `.side-sub-link` and the 1-10 `.side-level-grid`. The old `.side-section`/`.side-section-label` classes and divider are gone. Same block on all 13 sidebar pages (`index.html`, `projects.html`, the 11 `object-detect/` pages); `games/` no longer has the sidebar.

**As of 2026-09-25, `index.html` no longer uses the top nav described below.** Per Avi, the homepage now has a clean, fixed left sidebar (`.site-side`, 200px, white with a `--line` right border, light-editorial tokens — NOT the dark `/hp` sidebar) with an "AR" wordmark and three links: Home (`index.html`), AI Projects (`projects.html`), Games (`#` placeholder, no page yet). The top of the page (`.top-bar`) holds only one thing: the "Download Resume" button, right-aligned. The "Research" link was dropped from the homepage nav. Below 760px the sidebar collapses into a horizontal strip above the top bar (CSS only, no JS). Same day, Avi said this sidebar must be consistent and always present on every main-site page, so `projects.html` got the identical sidebar/top-bar block (CSS + HTML copied verbatim from `index.html`; only the `class="active"` link differs). **This sidebar is now the main-site nav.** Any new main-site page (e.g. a future Games page) must get the same `.site-side` + `.top-bar` block copied from `index.html`, wrap its content in `<div class="site-main">`, and be added as a link to the sidebar on every page. It does NOT apply to `/hp` pages (own dark sidebar), `tracker.html` (neon, unlinked), or `agents/` (standalone). The old top-nav notes below are kept for history; the "identical nav on index/projects" rule still holds, now for the sidebar. Also 2026-09-25: below the three main links, the sidebar has an "Object Detect" section (`.side-section` with `.side-section-label`, a "Summary" link, and a 5-column `.side-level-grid` of numbered links 1-10; the current page gets `.active`, a solid black cell for levels). It links to a **public copy** of the object detection project at `/object-detect` (summary) and `/object-detect/level-1` through `/level-10`, NOT to `/hp`. Per Avi, this is to show the general public the pipeline, separate from the HP application material. All sidebar/top-bar links use absolute paths (`/`, `/projects.html`, `/AvinashResume2026.pdf`) so the same block works at every folder depth. On mobile the section wraps to its own row, with the level grid as 10 columns.

**`object-detect/` (public copy of `/hp/object-detect-*`).** Created 2026-09-25 by copying all 11 `/hp` Object Detect folders (with their images/CSVs) and converting them with a scratchpad script: swapped the dark `/hp` sidebar CSS/HTML/toggle script for the main-site sidebar above; removed `content_group: 'HP Portfolio'` from `gtag('config')` (plain snippet, like `index.html`); removed the `noindex, nofollow` robots meta (these are meant to be public); replaced the "Working draft, not for external distribution yet." footer with "&copy; 2026 Avi Ravishankar"; rewrote internal links to `/object-detect/...`; and replaced the Summary dek's interview framing ("Take-home deliverable for a ... interview (round 4)") with a neutral one-line project description. Everything else, including Levels 9-10's HP ZGX Nano/Fury scaling writeups, is identical content. `/hp` was not touched. **These are now two independent copies**: an edit to a `/hp/object-detect-*` page (or a `build_levels.py` regeneration) does NOT flow to `/object-detect`, and vice versa. When Avi changes project content, ask whether it should go in both, and apply it to both if so. Styling differs only in chrome (sidebar, footer, dek); the Summary page keeps its Prettier formatting, like its `/hp` original. **The public Summary (`object-detect/index.html`) was further cleaned up on 2026-09-25, per Avi, and now intentionally differs from `/hp/object-detect-summary`:** no intro YouTube walkthrough video (removed along with its CSS and `embed_viewed` event; don't re-add it); no intro paragraph repeating the dek; the Level Roadmap table has no Status column (every level was "Done"); "Overall Narrative Arc" renamed "How the Levels Build"; sections reordered to Level Roadmap → How the Levels Build → Environment; and leftover unused CSS (slides-embed, panel-empty, level-status variants, roadmap-note) removed.

The **byte-for-byte-identical nav rule now applies within each design system, not across both**: `index.html` and `projects.html` must keep identical nav markup/CSS (light-editorial system, `index.html` is the source of truth for that pair); `tracker.html` keeps its own nav in the neon dark system, unlinked from the other two — it is no longer expected to match them visually. Nav links on `index.html`/`projects.html` (in order): Home, Projects, Research (external link, `target="_blank" rel="noopener"`, points to `avikravi.github.io/surgical-robotics-tissue-sim/dataset_viewer.html` — a separate repo, not a local page), Download Resume. The only permitted difference between `index.html` and `projects.html` navs is which link carries `class="active"`. If you change one of those two pages' nav, copy the change to the other verbatim. `tracker.html`'s own nav (with its extra "Tracker" link) can be updated independently.

## Tracker data schema (`tracker-data/applications.json`)

Array of objects:

```json
{
  "id": "string, unique, slug-hash format",
  "company": "string",
  "role": "string",
  "dateApplied": "YYYY-MM-DD, or empty string if unknown",
  "status": "applied | interviewing | offer | rejected | ghosted",
  "industry": "free-text tag, used for the filter chips (e.g. tech, academia, consulting, energy, robotics, automotive, finance, healthcare, manufacturing, industrial)",
  "location": "string, optional, currently not rendered in the UI",
  "link": "string, optional, job posting URL",
  "notes": "string, optional — also used to store Avi's personal fit-score ratings like 'Fit score: 85/100'"
}
```

`isExample: true` marks the placeholder seed entry — `scripts/add_application.py` auto-removes it the first time a real entry is added.

Don't invent statuses outside the five listed above — `tracker.html`'s `STATUS_CONFIG` object only knows those five and anything else silently won't render into a column.

## Resume data (`master_resume_data.json`)

Single source of truth for Avi's real work history — every bullet is tagged with its real metric and which industries it's relevant to. This exists so that any future resume-tailoring script never fabricates a metric: it should only ever select and reword from what's in this file.

**Never invent or embellish a metric, title, or date in this file or in any resume generated from it.** The file's own `unresolved_conflicts_for_avi_to_confirm` array currently documents a handful of open conflicts (e.g. team sizes, start dates, metric framing) between different past versions of Avi's resume — check that array before treating any entry it references as fully settled, and add to it rather than silently guessing if you find a new discrepancy.

As of 2026-08-10, `AvinashResume2026.pdf` (repo root, linked from the nav on all three main pages) is the single, ultimate source of truth for both content and formatting — it replaces the previous two-PDF setup (`AvinashResume.pdf` / `Avinash_Resume_2026.pdf`, both deleted) and the earlier `MASTERResume.docx` concept. No source `.docx` is currently on file for it, so the `formatting_preferences` field notes that tailored resumes should match this PDF's layout and content as closely as possible until Avi provides a source document to edit in place.

## Resume Tailoring Tool (`tailor/`, embedded in `tracker.html`)

A client-side-only feature: paste a company, role, and job description into the form in `tracker.html`'s "Tailor a Resume" section, and it generates a matched `.docx` resume and cover letter, downloaded directly in the browser. A second "Check Match Score" button scores the pasted JD against `master_resume_data.json` and shows a 0–100 fit score inline, without generating any documents. No backend, no build step.

- `tailor/matching-engine.js` scores each `master_resume_data.json` experience entry by keyword overlap against the pasted JD (industry tags count double), picks the top 5, and falls back to the 3 most recent roles if nothing scores. It deliberately excludes the Black Swan Yoga entry unless the JD mentions a specific yoga/fitness-studio signal (`BLACKSWAN_TRIGGER_WORDS`, deliberately narrow — generic business terms like "sales" or "customer-facing" were removed because they false-positived on unrelated technical JDs) — preserve that conditional-inclusion behavior if you touch this file.
- `tailor/scoring-engine.js` powers "Check Match Score". It blends `matching-engine.js`'s structured tag/skill overlap (70% weight) with raw-text cosine similarity (30% weight) into a single score, labeled Strong (≥65) / Partial (≥40) / Weak match. It reuses `tokenize`, `countTokens`, `scoreEntry`, and `shouldIncludeBlackSwan` from `matching-engine.js` — it has no module import, so `matching-engine.js` must be loaded first via a preceding `<script>` tag. The UI copy explicitly calls this a keyword/text-similarity heuristic, not a reasoning model — preserve that framing if you touch the score display.
- `tailor/doc-builder.js` builds `docx.Document` objects for the resume and cover letter from the selected entries. It skips any bullet flagged `NEEDS_DETAIL`/`NEEDS_VERIFICATION` — never remove that filter, since it's what stops unverified content from reaching a real generated resume. It also skips any bullet whose text matches a `SUSPICIOUS_PATTERNS` regex (`NEEDS_`, `PLACEHOLDER`, `unresolved`, etc.) as a second safety net in case unverified/internal-note text ever reaches this stage without the flag being set, logging a console warning when it does.
- `tailor/app.js` wires both buttons: "Generate Resume & Cover Letter" calls into `doc-builder.js` and downloads both `.docx` files via `docx.Packer.toBlob`; "Check Match Score" calls `computeMatchScore` from `scoring-engine.js` and renders the score inline.

Script load order in `tracker.html` matters and must stay: `matching-engine.js` → `scoring-engine.js` → `doc-builder.js` → `app.js`.

The `docx` library is loaded from a CDN `<script>` tag in `tracker.html`'s `<head>` (before any other script), pinned to a specific version — currently `https://unpkg.com/docx@8.5.0/build/index.umd.js`. **That exact path matters**: `docx@8.5.0`'s package.json points `main` at `build/index.umd.js`, not `build/index.js` — the latter 404s. If you ever bump the pinned version, re-check the package's actual `main`/`unpkg` field on unpkg before assuming the path still works, and confirm the loaded bundle still attaches `window.docx` (check that it's a UMD build, not an ESM-only one — newer `docx` versions dropped the UMD global build entirely).

`tailor/app.js` fetches `master_resume_data.json` with a plain relative `fetch()`, so this feature only works when `tracker.html` is served over HTTP(S) — opening it directly as a `file://` URL will fail the fetch (browsers block `file://` XHR/fetch to local files). Test locally with a static HTTP server, not by double-clicking the file.

## Analytics

As of 2026-09-13, every page in this repo carries the same Google Analytics 4 (gtag.js) snippet, pasted verbatim right after the opening `<head>` tag, Measurement ID `G-JVHGKBB8PD`:

```html
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-JVHGKBB8PD"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-JVHGKBB8PD');
</script>
```

There's no shared layout/build step in this repo, so the snippet is duplicated into all 38 HTML files individually (24 + the 11 `object-detect/` pages, `games/index.html` and `games/thermostat/index.html` added 2026-09-25, `kalshi/index.html` added 2026-10-10, and `texans/index.html` and `clutch/index.html` added 2026-10-17, and `signspark/index.html` added 2026-10-18, which use the plain snippet, not `content_group`) rather than living in one place: `index.html`, `projects.html`, `tracker.html`, `agents/index.html`, `hp-pmm-worksheet.html`, `zgx-nano-case-study.html`, and every `hp/*/index.html` page (eighteen of them). **Any new page added to this repo must get this same snippet pasted after its `<head>` tag** — it's easy to forget since there's no template enforcing it. One Measurement ID covers the whole `avikravi.github.io` domain, so nothing else needs to change if a new page is added elsewhere on the site.

Every page under `hp/` (all 18: `index.html`, `case-study/index.html`, `use-cases/index.html`, `youtube/index.html`, `ai-research/index.html`, `p66-example/index.html`, `30-60-90/index.html`, `object-detect-summary/index.html`, `object-detect-level-1/index.html` through `object-detect-level-10/index.html`) passes an extra `content_group: 'HP Portfolio'` parameter in its `gtag('config', ...)` call — a deliberate deviation from the plain snippet used elsewhere, added 2026-09-13 so Avi can filter GA4 reports (Engagement > Pages and screens, Path exploration) down to just visitors exploring the HP portfolio, separate from the rest of the site. Each page already has a distinct `<title>`, which combined with `content_group` is what makes per-page dwell time, click-through paths, and unique-visitor counts within `/hp` reportable in GA4 without any further code — this needs no additional event tracking, since GA4's default collection already measures page views, per-page engagement time, and users automatically on every full-page navigation. If a new `hp/` page is added, its `gtag('config', ...)` call must include this same `content_group` parameter — copy the pattern from any existing `hp/*/index.html` file.

### Self-exclusion (keep Avi's own visits out of the numbers)

As of 2026-09-13 (13 files as of 2026-09-19's `/agents` addition, 20 files as of 2026-09-20's five new `/hp/object-detect-level-*` pages, 24 files as of 2026-09-21's four more `/hp/object-detect-level-7` through `-10` placeholder pages), every one of them has a small inline script *immediately before* the gtag.js `<script>` tag (order matters — Google's disable flag must be set before the tag library loads):

```html
<!-- Google Analytics self-exclusion (must run before the tag below) -->
<script>
  (function () {
    try {
      var params = new URLSearchParams(window.location.search);
      if (params.get('ga_optout') === '1') {
        localStorage.setItem('ga_opt_out', 'true');
      } else if (params.get('ga_optout') === '0') {
        localStorage.removeItem('ga_opt_out');
      }
      if (localStorage.getItem('ga_opt_out') === 'true') {
        window['ga-disable-G-JVHGKBB8PD'] = true;
      }
    } catch (e) {}
  })();
</script>
```

This uses GA4/gtag.js's own documented opt-out mechanism (`window['ga-disable-<MEASUREMENT_ID>'] = true`). Avi opts out once per browser by visiting any page on the site with `?ga_optout=1` appended (e.g. `https://avikravi.github.io/?ga_optout=1`) — that sets a `localStorage` flag under the `avikravi.github.io` origin, which every other page on the site checks on load, so the opt-out follows him across all 24 pages without needing to repeat it per page. `?ga_optout=0` on any page clears the flag again (e.g. for testing that tracking is actually live). Caveats worth knowing: this is per-browser-profile, not per-computer — a different browser, a different OS user profile, or an incognito/private window won't inherit the flag and will still be tracked unless opted out separately in each; clearing site data/localStorage for `avikravi.github.io` also resets it. This client-side flag must stay in every page's `<head>`, ahead of the gtag.js script tag specifically (not just anywhere in `<head>`) — if a new page is ever added, copy this whole block plus the GA snippet from any existing page, in that order.

### Custom events for cross-origin embeds

Added 2026-09-14. GA4's automatic page-view/engagement tracking can't see *inside* a cross-origin `<iframe>` (no DOM access), which is a blind spot for the `/hp` pages that embed interactive content rather than just linking out. Manual `gtag('event', ...)` calls fill that gap:

- `hp/youtube/index.html`'s `playVideo(card)` function fires a `video_select` event (`video_title`, `video_type`, `video_id`) on every real click — it's only ever invoked from a click handler (never called on initial page load), so every event genuinely represents a visitor choosing a video, not the default-active P66 card firing on load.
- `hp/ai-research/index.html`'s and `hp/p66-example/index.html`'s embedded `<iframe>` (both `loading="lazy"`) fire an `embed_viewed` event (`embed_name`) on `onload` — since they're lazy-loaded, this only fires once the visitor actually scrolls the embed into view, not on page load, so it's a real signal they saw the interactive content and not just landed on the page.
- The "open in its own tab" fallback links on both those pages fire `embed_open_new_tab` (`embed_name`) on click; `p66-example`'s GitHub source link fires `p66_github_click`.
- `hp/object-detect-level-7/index.html`'s five YouTube `<iframe>`s (added 2026-09-21, also `loading="lazy"`) each fire their own `embed_viewed` event with a distinct `embed_name` (`level7_clip_1` through `level7_clip_5`) on `onload`, same reasoning as the ai-research/p66-example embeds. No "open in new tab" link for these — YouTube's own player chrome already offers that.

All of these guard with `typeof gtag === 'function'` before calling it, matching the defensive style of the self-exclusion snippet above. If a future `/hp` page embeds another cross-origin iframe or interactive widget, follow this same pattern (an `embed_viewed` on lazy `onload`, plus click events on any explicit follow-through links) rather than leaving it untracked.

## Conventions

- No sudo/admin needed for anything in this repo.
- Avi is on Windows (PowerShell), so prefer PowerShell-compatible instructions when giving him commands to run himself, though Claude Code's own tool calls handle git/file operations directly.
- Git author identity is `Avi Ravishankar <avikravi@gmail.com>` — already configured locally; don't reconfigure without being asked.
- Line endings: this repo is edited from both Windows and other environments; expect harmless LF→CRLF warnings from git on Windows — these are not errors.
- Keep commits scoped and the commit message descriptive of the actual content change (e.g. "Add application: Rivian", not "update").
- **Never mention compensation, salary, or pay figures anywhere on the site.** As of 2026-08-27, Avi explicitly asked that no page ever reference a dollar comp figure — this came up because a chat reply (not any page) mentioned a target salary number, and he wants the whole public site to stay silent on compensation entirely, not just the page that prompted it. If asked to discuss comp in future work, do it in chat only, never in a file that gets published.

## Kalshi dashboard: exact money (NON-NEGOTIABLE)

Added 2026-10-11 at Avi's explicit instruction; this overrides any older note in this file about rounding,
tolerances or `money()`. The math must be EXACT everywhere:

- **Computation:** every amount, price, contract count and fee is a `decimal.Decimal` parsed straight from Kalshi's
  string (`kalshi_common.to_decimal`, which refuses floats). Context precision 50. No `float(`, no `round(`, no float
  literals, no fixed-precision format specs (`{:.2f}`, `%.2f`) in `scripts/kalshi_*.py`. Every derived value is exact
  arithmetic: cost = contracts × price + opening fees; payout = sale proceeds − closing fees (+ settlement);
  profit = payout − cost; category totals, chart day totals and running totals are exact sums.
- **Kalshi's own rounding** lives ONLY in `scripts/kalshi_rules.py` (the only file allowed to call `quantize`):
  the documented fee-rounding rule (balance change floored to the member's precision, rounding fee, per-order rebate
  accumulator, from docs.kalshi.com/getting_started/fee_rounding) and `app_display_cents` (used only to compare against
  figures read off the app in the CSV fallback). Kalshi documents two balance precisions ($0.01 retail, $0.0001
  direct); `kalshi_fetch.choose_balance_precision` uses whichever reconciles EXACTLY and records it in
  `data.json` `ledger.balance_precision_matched`. Never assume one.
- **Storage:** every amount in `kalshi/data.json` is a full-precision decimal STRING (`kalshi_common.dec_str`: no
  exponent, trailing zeros trimmed, never rounded). Never a JSON number. Totals (open totals, realized P&L, category
  totals, chart day/running totals, best/worst) are computed in Python and stored.
- **Display:** the page does NO arithmetic on money; it only formats stored strings (trim trailing zeros, at least 2
  decimals: `$2.00`, `$1.997`, `+$1.4878`). `Number()` is allowed only on lines marked `// plot-coordinate`
  (Chart.js positions), `// date-part` or `// layout`; labels and tooltips use the strings. The one rounded figure is
  the win-rate percentage (a ratio, not money), shown with "≈". Axis tick labels come from Chart.js's scale.
- **Reconciliation:** zero tolerance. Expected cash (deposits + credits + sale proceeds + settlement payouts −
  purchase costs − all fees, from API data alone) must EQUAL `balance_dollars`, and net P&L must equal cash +
  open bets at the current bid − money in, digit for digit. Otherwise the write is blocked and the exact differences
  are printed.
- **Headline net P&L (2026-10-11):** = realized P&L − deposit fees + unrealized P&L of open bets at the current bid,
  i.e. exactly the sum of every Bets row's profit minus the deposit fee (`summary.net_pnl_basis = "bets_at_bid"`).
  Account value = cash + open bets at bid. Kalshi's own `portfolio_value` (cents) is NOT used for the headline; it's
  stored as `summary.kalshi_open_value` and shown as a secondary line ("Kalshi values open bets at $X"), because on
  game days it drifts from the bids and made the headline disagree with the rows. Open bets with no bid are counted
  in `summary.unvalued_open` and left out. CSV fallback keeps its snapshot basis (`"snapshot"`). Tested: headline ==
  rows − deposit fee in every state (no open bets, open bets, moved prices), and on screen (All time footer −
  deposit fee == headline).
- **Tests (run in the workflow before any write):** `test_kalshi_lint` (AST + page lint for the rules above),
  `test_kalshi_exact` (golden values, every identity, round-trip, zero-tolerance reconcile, cent rule + docs
  accumulator example), `test_kalshi_property` (hypothesis vs. an independent ledger simulation),
  `test_kalshi_display` (headless Chrome render: every shown amount == its stored string, every row adds up on
  screen; locally on a Mac where headless Chrome hangs it skips, use its `--serve` mode; in CI a hang fails),
  `test_kalshi_mutation` (reintroduces a float() parse and 2-decimal rounding; both must be caught).
  `test_kalshi_js` (Node, via tests/js/harness.js: exact.js vs Decimal property test; bets.js filtering, facet
  counts, month groups, Open group and footer totals vs an independent Python implementation for ~170 filter
  states on the fixture and on live data.json; URL state round-trip and "Reset to all time"). The display test
  renders #bets, #bets?status=open, #bets?status=lost&cat=NFL, #bets?from=2026-09-01 and #overview and checks
  every amount, every row's equation (open bets too), fills summing to rows, month/footer totals, All time
  footer = realized + unrealized, the Overview money equation (deposited + bonus + profit = account value), parlay legs and nav. Arithmetic on money in the page or bets.js fails the lint;
  it must go through exact.js.
  Never weaken a test or add a tolerance to make data fit; find the real rule instead.

## Kalshi security tests (`kalshi/securitytests/`)

Added 2026-10-12 at Avi's request; we keep adding to it over time. Run in the workflow as "Run security tests",
after "Run tests" and BEFORE the fetch step, so a failure stops the job before the secrets are used. Local run:
`python -m unittest discover -s kalshi/securitytests -v`. See `kalshi/securitytests/README.md` for what each file checks.

- Secret detectors live in `sec_helpers.SECRET_PATTERNS` / `SENSITIVE_NAME_PATTERNS`; every new detector needs a fake
  example in `SecretPatternSelfTests` proving it fires.
- Never put a real or realistic secret (or a literal UUID) in any file: the repo-wide scan fails on it. Build fakes at
  runtime by joining pieces. Failures print file, line and pattern name, never the secret.
- `kalshi/data.json` must never contain order/fill/account IDs, tickers, UUIDs or emails.
- Secrets are referenced only in the workflow's "Fetch from Kalshi API" step, via `env:`; the bot commits only
  `kalshi/data.json`. `.gitignore` must keep `.env*`, `*.pem`, `*.key`, `id_*`, `Kalshi-*.csv` and
  `.claude/settings.local.json` out of git.
- Never weaken a security test to make it pass. If one finds a real secret: rotate it first, then remove it (deleting
  it in a new commit leaves it in history).

## Reporting format (end every task with this)

Avi relays reports to a reviewer who can't see the repo. End every task with a report in exactly this structure:

### Summary
2–3 sentences: what changed and whether it worked.

### Numbers check
A table of every key figure the task touches. For `/kalshi` that means net P&L, account value, money in (deposit vs referral), fees, win rate or won/pending, open positions (each with cost and current value), category totals, and per-bet rows for every closed bet (title, side, buy price, sell price, contracts, fees, profit). Show before → after for anything that changed.

### Assertions & tests
Each check run, pass/fail, and actual vs expected for any failure.

### Assumptions
Anything inferred rather than verified (column meanings, API field behavior, categories, titles). Mark each verified or unverified.

### Problems / open questions
Bugs noticed but not fixed, data that looks wrong, anything uncertain. Say "none" if none.

### Files changed
Path + one line each.

## Keeping this file updated

When you make a structural change to this repo — a new page, a new data schema field, a new script, a change to the design tokens, a new top-level convention — update the relevant section of this file and `README.md` as part of that same commit. Don't wait to be asked. If you're unsure whether a change is "structural" enough to warrant a doc update, err toward updating.
