# Release report — 2026-12-10

Status: READY FOR PUBLICATION APPROVAL. Goal remains ACTIVE, not COMPLETE.

Release code/evidence commit: `f74a01b786de4d71191f5d8b2ec4ebd5c5886be1`.
Working branch: `codex/production-readiness-2026-12-09`.
Remote baseline/rollback: `21cf12964c2c557b52cdbae3d3ae2627b92a993c` (existing main).
Original local rollback ref: `codex/rollback-2026-12-09` at 052e7b1.
Repository: https://github.com/dogukanerer/equity-evidence-lens
Production URL: https://dogukanerer.github.io/equity-evidence-lens/
The URL returns HTTPS 200 for the OLD release. New dashboard is locally verified only.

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
| Python 3.12 CI | NOT_RUN remotely | Matrix prepared for 3.12/3.14; remote execution awaits authorized push |
| New public deployment and live acceptance | BLOCKED | Awaiting explicit user approval for remote push and public deployment |

## Corrections and limits

See INDEPENDENT_REVIEW.md for independently reproduced findings and fixes. Production packaging now enforces common core/proxy/B20 tip, recomputes derived comparisons/alerts, checks integrity, and refuses partial or invalid evidence. API failures retain the prior timestamp and explicitly show unavailability; missing NAV remains unavailable, currency is not guessed, and timing differences are visible. Legacy patch compatibility tests now verify the production packager includes alert artifacts instead of requiring obsolete copy commands.

No transactions, wallets, secrets, paid resources, public pushes or new deployment were performed. RPC observations depend on provider honesty; manifests are not state proofs. Sampling can miss intervening changes. Public RPC/rate limits and GitHub scheduling remain operational risks. No full third-party vulnerability scanner or automated WCAG audit was run; neither is represented as passing.

## Publish and rollback

Proposed authorization: push reviewed branch and integrate into `main` of the same repository, preserve visibility, use existing GitHub Pages and existing Actions with no new charges (incremental spend ceiling $0), dispatch refresh/deploy, verify actual HTTPS desktop/mobile behavior and evidence. Reconcile any newer main observations before pushing; never force-push. On a bad release, preserve evidence and use a reviewed recovery commit/deployment per DEPLOYMENT.md.

Until live verification succeeds, acceptance criteria 8–9 for the NEW release remain incomplete and the goal must not be marked COMPLETE. Competition package is a draft for manual submission only.

Visual evidence: qa/desktop.jpg, qa/mobile.jpg, qa/preview.jpg. These are local QA artifacts and excluded from the public bundle.
