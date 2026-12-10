# Independent data and security review

Review completed: 2026-12-10 (Europe/Istanbul), following initial review on December 9. Reviewed directly from source and isolated temporary-copy reproductions, independently of the implementation claims. Scope: Python collectors, immutable evidence validation, calculations, official API adapter, static renderer, packaging and CI. Browser and production HTTPS acceptance are separate checks. No unresolved high/critical findings remain in this reviewed scope.

## Findings and disposition

| Finding | Severity | Status | Evidence / correction |
| --- | --- | --- | --- |
| Mixed core/B20 block presentation | High | FIXED, independently reverified | Original reproduction accepted B20 block 67750373 alongside core block 68194992. Repeating the valid-manifest stale-B20 reproduction now raises `B20_NOT_PINNED_TO_LATEST_CORE`; prior output remains byte-for-byte unchanged. Build also checks proxy tip number/hash. |
| Unbounded decimal exponent expansion from API | High availability impact | FIXED | A small `1e-1000000000` JSON number would expand to approximately a gigabyte during fixed-point formatting. Bound exponent and significant digits before formatting. Regression covers extreme positive/negative exponents. |
| Historical file omitted from integrity manifest | Medium | FIXED | Changed an older AAPLc raw supply from 600017259753 to 0 and removed the history digest: validation previously accepted 26 records. Existing history now requires its manifest digest. |
| Large-value decimal rounding | Medium | FIXED | Percentage and B20 display subtraction inherited the default 28-digit context. Explicit 170-/130-digit contexts preserve uint256-scale results; regressions verify complete digits. |
| Noncanonical or impossible ABI values | Medium | FIXED | Public export accepted Unicode digits, leading zeros, boolean decimals and values above uint256. Strict canonical ASCII/range checks now reject them; B20 normalization enforces ABI range. |
| Standalone export/header validation gaps | Low | FIXED | Direct public validation now checks chain/hash; collection rechecks timestamp along with block number/hash. |
| Derived comparison/alert semantics | Medium | FIXED, independently reverified | Packaging recomputes comparison and alerts from validated history. Adversarial regressions with forged values and matching file manifests now raise `COMPARISON_SEMANTIC_MISMATCH` and `ALERT_SEMANTIC_MISMATCH`. |

## Verification performed

- PASS: final 115 targeted tests: `python3 -m unittest tests.test_build_site tests.test_reference_api tests.test_auto_history tests.test_publish_site tests.test_equity_lens tests.test_b20_native_probe tests.test_b20_history.B20HistoryTests -q`. Includes adversarial derived-data tampering, stale B20 tips, exponent expansion, numeric precision, NULL handling and outage retention.
- PASS: independently built the complete current 18-file production bundle in an isolated temporary directory, including official API evidence.
- PASS: separate temporary-copy renderer checks for NULL NAV, differing API/RPC supplies, failed API refresh with retained historical values, and explicitly unknown NAV currency. No test fixtures were written to product evidence.
- PASS: all four existing local evidence validators on the historical baseline: 26 core, 23 proxy and 21 B20 observations; alerts `CURRENT_VERIFIED`.
- PASS: source inspection confirms fixed RPC/API origins, read-only RPC method allowlisting, redirect rejection, bounded response sizes, request timeouts, escaped visible dynamic strings, and no transaction/signing or credential collection.
- NOT_RUN in this review: independent browser execution, live-source verification, hosted HTTPS verification. These must be recorded separately; source inspection is not visual acceptance.

## Remaining limits

RPC observations assume provider honesty and are not cryptographic state proofs. SHA-256 manifests are integrity checks, not signatures against an attacker able to rewrite both files and manifests. Sampled changes do not identify the exact intervening event. API data is not pinned to the RPC block; the renderer labels this timing limitation, missing values and unknown currency. This review clears the data/security/build findings above; it does not substitute for the root agent's complete regression suite, browser acceptance, deployment permission or hosted HTTPS verification.
