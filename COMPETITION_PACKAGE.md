# Equity Evidence Lens — submission preparation

Research checked 9 December 2026. Draft only: nothing has been posted or submitted. Release completion details are recorded below and in `RELEASE_REPORT.md`. The user must personally publish the demo and submit the entry.

## Eligibility assessment

The official deadline is **12 December 2026, 23:59 UTC**, which is **13 December 2026, 02:59 Europe/Istanbul**. The campaign runs 5 November–12 December. The page accepts new products and additions to existing products; a token launch is optional. Its FAQ excludes projects enabling US-user trading. This product has no trading flow. [Campaign and deadline](https://www.base.org/stocksmaxxing)

The rules require meaningful Base integration, original work or properly licensed components, and disclosure of work created during the campaign. Entrants must be at least 18, meet residency and affiliation restrictions, and teams may contain up to five eligible members. Personal eligibility is **NOT VERIFIED**. The user must review those declarations themselves. [Rules, sections 4–6](https://www.base.org/stocksmaxxing/rules)

**Recommended track: Programmable Stock Markets, with qualification.** Its market-infrastructure scope is a plausible fit for reproducible stock-token evidence. A read-only dashboard is not automatically a new market primitive; acceptance remains the judges' decision. Position the reusable evidence exports, correct B20 accounting, and source reconciliation as the contribution. Do not claim guaranteed eligibility, endorsement, rewards, or an autonomous trading agent. [Track description](https://www.base.org/stocksmaxxing)

The user must publish a demo post tagging `@buildonbase` and complete the official form. Automated submissions are void. Submission is incomplete until the form is received. [Rules, section 5](https://www.base.org/stocksmaxxing/rules)

## English descriptions

**Short:** Equity Evidence Lens makes Base tokenized-stock observations inspectable: contract supply, B20 multiplier accounting, source timestamps, historical changes, and downloadable evidence, without a wallet connection or trading transaction.

**Long:** Equity Evidence Lens is a read-only monitoring tool for tokenized stocks on Base. It starts with AAPLc, NVDAc, and TSLAc and helps users trace a displayed observation back to its contract, block, source, and collection time. Its Python collection pipeline preserves history and produces JSON artifacts for independent inspection. B20 diagnostics distinguish raw token supply from multiplier-adjusted display units and check the arithmetic at a pinned block. Historical differences are observations to investigate, not automatic security findings. File hashes help verify exported-file integrity; they are not cryptographic proofs of blockchain state or backing. The product does not infer reserves, ownership rights, or trading eligibility from token supply. No wallet signature, custody, or transaction is required.

The completed release adds an English-first interface with Turkish support, timestamp-based freshness, asset-filtered change review, and official Coinbase API reference observations. API supply and NAV retain their separate observation times; NAV is not presented as an executable price, and unspecified currency is not guessed.

## Original work and release evidence

Existing campaign-period work visible in the repository includes Base observation history, comparison/export manifests, event review, limited proxy diagnostics, and B20 native multiplier probes/history. These already exist; do not relabel them as new work from this completion pass. Git records inspected include observation commit `3807a6f` dated 8 December 2026. File timestamps alone do not establish authorship or release dates.

For the final form, attach the exact completion-pass diff and acceptance evidence from `RELEASE_REPORT.md`. Describe only merged, tested features and separate earlier work from subsequent extensions. Completion-pass additions: bilingual responsive dashboard and evidence downloads; official API collection with NULL handling, bounded pagination and outage retention; strict common-block packaging, recomputed derived-data validation, precision and integrity fixes; safe CI publication and documented rollback. Earlier collector/history features remain attributed to the existing project. Implementation range: `21cf129..49f28f6`, including the history-preserving merge.

| Evidence | Value |
| --- | --- |
| Repository | https://github.com/dogukanerer/equity-evidence-lens |
| Approved release source commit | `49f28f6`; deployed evidence `5cfab40fa4bf2aa46d210d3f150fcbc0b2b9d989` |
| Public HTTPS URL | https://dogukanerer.github.io/equity-evidence-lens/ — verified live 10 December 2026 |
| Demo video / X URL | User must record and publish |
| Tests and independent review | 186 tests passed on CI Python 3.12/3.14; independent review closed high/critical findings; public desktop/mobile and JSON download passed |
| Users / revenue / awards | No verified claims available |

## Two-minute demo script

Record the verified public release at https://dogukanerer.github.io/equity-evidence-lens/. Keep the current block/time visible; live counts can increase with scheduled refreshes.

1. **0:00–0:20:** Open the dashboard. “Token supply is not proof of reserves. This tool shows what was observed and where it came from.” Show the displayed collection time and freshness state.
2. **0:20–0:45:** Inspect one asset. Show its contract address, block reference, raw supply, and available source links. Follow the block link.
3. **0:45–1:10:** Show the B20 evidence artifact or integrated view actually present in the release. Explain raw supply versus multiplier-adjusted units. Do not imply that an unobserved corporate action occurred.
4. **1:10–1:35:** Inspect a real historical comparison. Explain that differences require investigation and are not incident verdicts. Show absent or stale data honestly if encountered.
5. **1:35–1:55:** Open the JSON evidence and integrity manifest. Explain the distinction between file integrity and chain-state proof.
6. **1:55–2:00:** End on the actual URL and repository. “Read-only evidence infrastructure for builders and researchers.”

## X draft

Building Equity Evidence Lens on Base: inspect tokenized-stock supply, B20 multipliers, timestamps and historical changes, with downloadable evidence. Read-only; no wallet needed. Demo: [YOUR_VIDEO_URL] App: https://dogukanerer.github.io/equity-evidence-lens/ @buildonbase

## Form answer draft

The official form link could not be inspected through the research tool, so these are reusable answer blocks, not a claim about its exact fields. Open the submission link from the [official campaign page](https://www.base.org/stocksmaxxing).

- **Project:** Equity Evidence Lens.
- **Track:** Programmable Stock Markets — market evidence infrastructure; category acceptance is subject to review.
- **Problem:** Token units, underlying exposure, reference values, and source freshness are easy to confuse. Builders need inspectable observations and explicit limitations.
- **Solution:** Use the short or long description and completed-release paragraph above.
- **Base integration:** Read-only Base mainnet RPC observations and B20/ERC-8056 accounting diagnostics. Official Coinbase Tokenized Stocks API observations are independently timestamped and compared without assuming a common block.
- **What was built during the campaign:** Provide the verified commit range and feature list from the release report; distinguish existing components from completion-pass changes.
- **Team / contact / residency / eligibility:** User to complete accurately; do not infer from timezone or account name.
- **Traction:** No verified usage metrics claimed.
- **Links:** Final verified URL, repository, user-published video and X post.

## Technical research and integration recommendations

The public API requires no key and exposes stock metadata and reference data. NAV is a last-published reference value with its own timestamp, not executable pricing. Missing fields require explicit interpretation; zero scalar values may be omitted. Keep API retrieval time separate from NAV update time and RPC block time. [API overview](https://docs.base.org/sdks/tokenized-stocks/overview)

Implement bounded pagination with unchanged query parameters and repeated-cursor protection. Address-match records rather than trusting mutable tickers. The list returns `tokens` and optional `next_page_token`; HTTP 503 is an advertised unavailable state. [List API](https://docs.base.org/sdks/tokenized-stocks/api-reference/list-tokenized-stocks)

The dedicated supply endpoint returns a JSON number already normalized by decimals. It is token units, not underlying shares. Preserve decimal text/precision and disclose that API and pinned-RPC observations may differ in time rather than treating every discrepancy as corruption. [Supply API](https://docs.base.org/sdks/tokenized-stocks/api-reference/get-token-total-supply)

B20 extends ERC-20; metadata is mutable. Corporate actions preserve raw balances and change the UI multiplier. Scheduled changes mature by timestamp without another event. A frozen NAV during an action is not necessarily a broken feed. Treat ERC-1967 proxy results as limited diagnostics for native B20 assets. [Integration guide](https://docs.base.org/build-on-base/integrate-defi/list-tokenized-stocks), [Cobalt multiplier reference](https://github.com/base/base-std/blob/main/changelog/02_Cobalt_B20Asset_multiplier.md)

## Competitive positioning

The campaign showcase lists Blocktronics (forensic token data), Deri Protocol (stock-position infrastructure), Manic Trade (short-duration options), and Glider (automated portfolios). These are relevant comparisons, not audited quality rankings; the showcase does not constitute endorsement. [Official showcase](https://www.base.org/stocksmaxxing)

Glider's own site emphasizes portfolio rebalancing and shareable strategies. This gives Lens a narrower complementary role: explain the provenance and interpretation of stock-token observations before another system uses them. [Glider](https://glider.fi/)

Blocktronics' site and Manic's application were inaccessible to the research tool; Deri's public page required JavaScript. Their detailed functionality was not independently tested. Avoid claims that Lens is the first, only, or best tool, or that competitors lack evidence exports. The strongest defensible demo is the actual chain-to-export inspection flow.
