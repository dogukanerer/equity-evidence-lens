"""Public packaging boundaries and retention regressions; no network."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.build_site import BASE, PUBLIC_DATA, ASSETS, EvidenceError, build, validate_links


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'source'
        self.root.mkdir()
        for name in (*PUBLIC_DATA, *ASSETS, 'index.html', '.nojekyll'):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BASE / name, target)
        self.out = Path(self.temp.name) / '_site'

    def test_only_public_files_and_repeatable_build(self):
        (self.root / '.env').write_text('PRIVATE=secret')
        (self.root / 'data/private.json').write_text('{}')
        first = build(self.root, self.out)
        (self.out / 'stale-secret.txt').write_text('must disappear')
        second = build(self.root, self.out)
        self.assertEqual(first['sha256'], second['sha256'])
        self.assertEqual(set(first['sha256']), set(PUBLIC_DATA) | set(ASSETS.values()) | {'index.html', '.nojekyll'})
        self.assertFalse((self.out / 'stale-secret.txt').exists())
        self.assertFalse((self.out / '.env').exists())

    def test_invalid_evidence_preserves_previous_output(self):
        build(self.root, self.out)
        before = (self.out / 'index.html').read_bytes()
        (self.root / 'data/history.json').write_text('{}')
        with self.assertRaises(EvidenceError):
            build(self.root, self.out)
        self.assertEqual(before, (self.out / 'index.html').read_bytes())

    def test_missing_required_group_and_symlink_fail_closed(self):
        target = self.root / 'data/b20_latest.json'
        target.unlink()
        with self.assertRaises(EvidenceError):
            build(self.root, self.out)
        target.symlink_to(BASE / 'data/b20_latest.json')
        with self.assertRaises(EvidenceError):
            build(self.root, self.out)
        self.assertFalse(self.out.exists())

    def test_forged_comparison_with_matching_hash_is_rejected(self):
        comparison = self.root / 'data/comparison.json'
        doc = json.loads(comparison.read_bytes())
        doc['results'][0]['raw_supply_delta'] = '123456'
        comparison.write_text(json.dumps(doc))
        manifest = self.root / 'data/manifest.json'
        metadata = json.loads(manifest.read_bytes())
        metadata['files_sha256']['comparison.json'] = hashlib.sha256(comparison.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(metadata))
        # Keep alert source hashes valid to isolate semantic comparison rejection.
        from scripts import event_review
        core, proxies, digests = event_review.inputs(self.root)
        alerts = self.root / 'data/alerts.json'
        alerts.write_bytes(event_review.jbytes(event_review.build(core, proxies, digests)))
        alert_manifest = self.root / 'data/alerts_manifest.json'
        metadata = json.loads(alert_manifest.read_bytes())
        metadata['files_sha256'] = {**digests, 'alerts.json': hashlib.sha256(alerts.read_bytes()).hexdigest()}
        alert_manifest.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(EvidenceError, 'COMPARISON_SEMANTIC_MISMATCH'):
            build(self.root, self.out)

    def test_stale_b20_tip_with_valid_hashes_is_rejected(self):
        history_path = self.root / 'data/b20_history.json'
        history = json.loads(history_path.read_bytes())
        history['snapshots'].pop()
        history_path.write_text(json.dumps(history))
        latest = self.root / 'data/b20_latest.json'
        latest.write_text(json.dumps(history['snapshots'][-1]))
        manifest = self.root / 'data/b20_manifest.json'
        metadata = json.loads(manifest.read_bytes())
        for name in metadata['files_sha256']:
            metadata['files_sha256'][name] = hashlib.sha256((self.root / 'data' / name).read_bytes()).hexdigest()
        manifest.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(EvidenceError, 'B20_NOT_PINNED_TO_LATEST_CORE'):
            build(self.root, self.out)

    def test_forged_alerts_with_valid_hashes_is_rejected(self):
        path = self.root / 'data/alerts.json'
        doc = json.loads(path.read_bytes())
        doc['event_count'] += 1
        path.write_text(json.dumps(doc))
        manifest = self.root / 'data/alerts_manifest.json'
        metadata = json.loads(manifest.read_bytes())
        metadata['files_sha256']['alerts.json'] = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(EvidenceError, 'ALERT_SEMANTIC_MISMATCH'):
            build(self.root, self.out)

    def test_optional_reference_rejects_unapproved_source(self):
        (self.root / 'data/reference_api.json').write_text(json.dumps({
            'schema_version': 'equity-reference-api-1', 'source_url': 'https://evil.example',
            'chain_id': 8453, 'status': 'UNAVAILABLE', 'assets': []}))
        with self.assertRaisesRegex(EvidenceError, 'INVALID_REFERENCE_SOURCE'):
            build(self.root, self.out)

    def test_refuses_source_output(self):
        with self.assertRaises(EvidenceError):
            build(self.root, self.root)

    def test_link_validation(self):
        validate_links('<a href="data/later.json">JSON</a><h2 id="top"></h2><a href="#top">Top</a>', {'data/later.json'})
        for link in ('../secret', '/data/later.json', 'javascript:alert(1)', '#absent', '//evil.example'):
            with self.subTest(link=link), self.assertRaises(EvidenceError):
                validate_links(f'<a href="{link}">test</a>', {})


if __name__ == '__main__':
    unittest.main()
