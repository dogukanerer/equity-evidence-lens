# Release report — 2026-12-10

Status: RELEASED AND VERIFIED. All ten required release acceptance criteria satisfied on 2026-12-10.

Release code/evidence commit: `f74a01b786de4d71191f5d8b2ec4ebd5c5886be1`.
Working branch: `codex/production-readiness-2026-12-09`.
Remote baseline/rollback: `21cf12964c2c557b52cdbae3d3ae2627b92a993c` (existing main).
Original local rollback ref: `codex/rollback-2026-12-09` at 052e7b1.
Repository: https://github.com/dogukanerer/equity-evidence-lens
Production URL: https://dogukanerer.github.io/equity-evidence-lens/
The NEW dashboard is deployed and verified on public HTTPS. Approved source: `49f28f6aee3a34baf20965f61a2a1e6da2b84aa0`. Deployed evidence commit: `5cfab40fa4bf2aa46d210d3f150fcbc0b2b9d989`. Documentation-only follow-up commits do not change the deployed artifact.

## Acceptance evidence

| Check | Result | Evidence |
|---|---|---|
| Existing work/history preserved | PASS | Three original untracked files untouched; merged both local and remote observations without truncation; 28 core, 25 proxy, 23 B20 records, 58 sampled changes |
| Real sources | PASS | Base chain 8453 RPC probe and complete pinned read at block 68194992; official API collected 5 pages at 2026-12-09T15:16:36Z; later remote observation at block 68224302 preserved |
| Regression suite | PASS | `python3 -m unittest discover -s tests -q`: 186 tests |
| Clean environment | PASS | Fresh `/tmp/equity-release-venv`, no installed dependencies; same 186 tests and build passed on Python 3.14 |
| Production build | PASS | `python3 scripts/build_site.py`; 18 allowlisted files; deterministic repeated build hashes |
| Data integrity/security | PASS | Independent review: 115 targeted tests, stale B20 tip and forged hash-valid derived files rejected; no unresolved high/critical findings |
| Desktop browser | PASS | Actual in-app browser, 1440×1000 viewport; English/Turkish, navigation, asset filter, contract disclosure and evidence download exercised |
| Mobile browser | PASS | Actual browser at 390×844; document width = scroll width = 390; Turkish view visually inspected; actual history.json download succeeded |
| Console/local requests | PASS | No captured errors/warnings; all 18 packaged files returned HTTP 200 with exact build bytes (pre-merge payload); final build links revalidated |
| Accessibility | PASS manual scope | Heading structure, labelled controls, keyboard-native controls, focus styling, skip link, chart accessible names, mobile readability inspected; no automated WCAG certification claimed |
| Performance | PASS bounded scope | Static HTML/CSS/JS, no framework, third-party browser request or runtime API dependency; total artifact below 400 KB; no field/Core Web Vitals claim |
| Secret/dependency check | PASS scoped | Secret-pattern scan found no matches in release source/data; Python standard library only, no new dependency installation; GitHub-maintained versioned Actions retained |
| Existing public HTTPS/source links | PASS | HTTPS 200 for existing Pages URL, official asset registry and BaseScan block 68224302 |
| Python 3.12 / 3.14 CI | PASS | Run 48512507605: both environments passed all 186 tests and production build |
| New public deployment and live acceptance | PASS | Run 48512511529: refresh and deploy succeeded; Pages status built, HTTPS enforced; live desktop/mobile, language, filter, disclosure and JSON download verified |

## Corrections and limits

See INDEPENDENT_REVIEW.md for independently reproduced findings and fixes. Production packaging now enforces common core/proxy/B20 tip, recomputes derived comparisons/alerts, checks integrity, and refuses partial or invalid evidence. API failures retain the prior timestamp and explicitly show unavailability; missing NAV remains unavailable, currency is not guessed, and timing differences are visible. Legacy patch compatibility tests now verify the production packager includes alert artifacts instead of requiring obsolete copy commands.

No transactions, wallets, secrets or paid resources were used. User-authorized non-force pushes and existing GitHub Pages deployment completed; additional spend $0. RPC observations depend on provider honesty; manifests are not state proofs. Sampling can miss intervening changes. Public RPC/rate limits and GitHub scheduling remain operational risks. No full third-party vulnerability scanner or automated WCAG audit was run; neither is represented as passing.

## Publish and rollback

Proposed authorization: push reviewed branch and integrate into `main` of the same repository, preserve visibility, use existing GitHub Pages and existing Actions with no new charges (incremental spend ceiling $0), dispatch refresh/deploy, verify actual HTTPS desktop/mobile behavior and evidence. Reconcile any newer main observations before pushing; never force-push. On a bad release, preserve evidence and use a reviewed recovery commit/deployment per DEPLOYMENT.md.

All ten acceptance criteria are now satisfied. Competition descriptions, demo script, X draft and form answer blocks are finalized in COMPETITION_PACKAGE.md. The user must record/publish the demo and submit personally; nothing was posted or submitted on their behalf.

Visual evidence: qa/desktop.jpg, qa/mobile.jpg, qa/preview.jpg. These are local QA artifacts and excluded from the public bundle.

## Final production evidence

- Deployment run: https://github.com/dogukanerer/equity-evidence-lens/actions/runs/48512511529 — refresh and deploy SUCCESS, completed 2026-12-10T09:15:07Z.
- CI: https://github.com/dogukanerer/equity-evidence-lens/actions/runs/48512507605 — Python 3.12 and 3.14 SUCCESS.
- Real automated refresh appended core/proxy/B20 observations, regenerated derived data, collected official API data, committed 5cfab40 and deployed successfully. Workflow remains active; daily cron 03:17 UTC / 06:17 Istanbul retained. This verifies current workflow operation, not a future scheduling SLA.
- Public observation: block 68518516, captured 2026-12-10T09:14:45.314181Z; 29 core observations and 61 sampled changes. Every prior observation preserved.
- All 17 served HTML/CSS/JS/JSON files returned HTTP 200 and exactly matched the deterministic package built from deployed commit. `.nojekyll` is a hosting control file and GitHub Pages does not serve it; it is not linked by the site.
- Public HTML SHA-256: `aadb2eeb99ab64784a98aa7b92c2b092e7ad50a3d96b93a71ccbf1baac8f70a0`.
- Real HTTPS browser tests: 1440×1000 desktop and 390×844 mobile; English/Turkish transition, NVDAc/TSLAc filters (21 rows each), disclosure, navigation, and JSON download PASS. Mobile width equals scroll width (390). Downloaded history bytes exactly match validated evidence. No captured browser console warnings/errors.
- Live screenshots: qa/live-desktop.jpg, qa/live-mobile.jpg, qa/live-preview.jpg.
- Remaining risks: provider trust, missed changes between samples, delayed GitHub schedules/public RPC outages, limited WCAG/performance test scope, category/personal eligibility subject to official review. No unresolved critical/high release blocker.
