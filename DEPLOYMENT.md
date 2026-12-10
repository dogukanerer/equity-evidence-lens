# Deployment and maintenance

The product remains a Python standard-library build and a static GitHub Pages site. No wallet, server, paid API, npm packages, or new account is required. Public evidence is sampled once daily, not streamed. No new paid service is authorized.

## Target and authorization

- Repository: https://github.com/dogukanerer/equity-evidence-lens
- Publishing branch: `main`; feature branches can run offline validation only.
- Hosting: existing GitHub Pages, environment `github-pages`.
- Expected URL: https://dogukanerer.github.io/equity-evidence-lens/
- Existing refresh workflow was active when inspected on 2026-12-09. Run `48082953850` completed successfully on 2026-12-08. This confirms the prior pipeline, not deployment of the new release.
- Remote pushes and public deployment of this release require the user's explicit approval. Local preparation does not publish. Keep the existing visibility and free hosting; do not enable billing or paid resources.

## Reproducible local release

Use Python 3.12 or newer. No dependency installation is needed.

```sh
python3 -m unittest discover -s tests -q
python3 scripts/build_site.py
python3 -m http.server 8000 --directory _site --bind 127.0.0.1
```

Open localhost in a real desktop and mobile browser and test the language control, filters, evidence downloads, and displayed block/source dates. This is a preview, not production acceptance. The build does not contact RPC or update evidence. It refuses missing required evidence, invalid hashes, mismatched sources, stale proxy/B20 tips, comparison or alert results inconsistent with the source histories, symlink inputs, unsafe links, or links to files excluded from the package. It validates a copied snapshot before rendering, publishes only a fixed list of HTML/CSS/JS/JSON files, and replaces an existing `_site` only after successful validation. Never serve the repository root publicly. The CLI prints SHA-256 digests for reproducibility; these establish file integrity, not blockchain state proof.

The source `index.html` remains the generated historical report used by existing data-validation scripts. The public `_site/index.html` is rendered by `engine/dashboard.py`. Modify the dashboard renderer and `web/assets`, not `_site`.

## Release procedure after approval

1. Record the existing production deployment/run and `main` SHA as the rollback point. Fetch latest `main` and preserve its complete observation history; do not overwrite it with an older local data directory. Reconcile with the approved release branch and repeat tests/build after integration.
2. Push only the reviewed release to the authorized repository/branch. `validate.yml` runs offline tests and production packaging on PRs and pushes. It has read-only credentials and cannot deploy.
3. Run `Equity Evidence - refresh and deploy` on `main`. Leave `refresh_data=true` to collect a new mature Base block and pinned proxy/B20 evidence. Use `false` only when intentionally deploying already reviewed evidence (for example, a renderer-only release or rollback).
4. The publish job validates prior data, refreshes sequentially, validates the complete output and builds `_site`, then saves only explicitly named evidence files. A rejected non-fast-forward push stops publication. It never force-pushes or silently rebases over concurrent remote changes. An upload/deployment requires all preceding steps to succeed.
5. Verify the actual HTTPS Pages URL after the deploy job succeeds: main page, CSS/JS, all JSON downloads, source/hash consistency, expected block/date, desktop/mobile behavior, console errors, and failed requests. Record deployment URL, commit/run, and results in `RELEASE_REPORT.md`. A green local build alone is not a live release.

## Failure handling and rollback

Collection, validation, commit, or build failure prevents uploading/deploying a new bundle; the previous GitHub Pages deployment remains available. A partial local refresh is never published. Do not manually copy partially generated files. If the commit succeeded but deployment failed, retry deployment with `refresh_data=false` on main after verifying the committed evidence. A failure after deployment must be assessed on the live URL; do not assume the old site is still active.

For a bad frontend release, prepare a normal revert of the offending code commit while retaining all newer valid observation data. Review and validate the revert, push only with authorization, then manually dispatch on `main` with `refresh_data=false`. Never reset/force-push main or erase the observation archive. If the evidence itself is invalid, disable scheduled refresh while investigating, preserve the problematic records in Git history, restore the entire last known-good public evidence bundle consistently, and deploy that reviewed recovery commit with refresh disabled. Re-enable the schedule only after fixing the cause and verifying a complete refresh.

Do not use a historical Actions rerun as a blind rollback: this workflow checks out current main. Rollback is an explicit, reviewed recovery commit. After rollback, repeat live HTTPS checks and record the recovered SHA and known data age.

## Maintenance

The existing schedule is `17 3 * * *` (03:17 UTC / 06:17 Europe/Istanbul). GitHub may delay or skip scheduled runs; the last successful observation timestamp is authoritative. Monitor Actions failures and inspect the observation age daily near release. No availability or refresh SLA is claimed.

The optional official API snapshot is independently timestamped and is never treated as block-pinned RPC evidence. API failure records `UNAVAILABLE` and retains the prior capture time; it does not block publication of verified chain evidence. Its source/schema, approved assets, and numeric fields are validated before packaging.

Public Base RPCs can time out, rate-limit, reject historic reads, or disagree. The collector stops instead of fabricating readings, and the site keeps its previous dated evidence. Retry after investigating provider status; never relax validators merely to obtain a green run. Adding a private/paid provider needs separate authorization and must not put credentials into public JSON or browser code.

The core/proxy/B20 archives have bounded capacities (inspect their constants before changing them). Plan a reviewed archive/retention extension before the limit; do not silently truncate history. Audit official asset addresses and protocol semantics when issuer/Base documentation changes. Use the per-component `--check-only` commands for offline integrity checks and the full unit suite after collector changes. Dependencies are the Python standard library plus versioned GitHub-maintained Actions; review Action upgrades before merging them.
