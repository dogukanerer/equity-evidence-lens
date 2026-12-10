#!/usr/bin/env python3
"""Validate immutable evidence and package only explicitly public files, offline."""
from __future__ import annotations

import argparse
import hashlib
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import sys
import tempfile
from urllib.parse import unquote, urlsplit

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / 'engine'))
from equity_lens import EvidenceError
from scripts import refresh_site, proxy_monitor, event_review, b20_history, reference_api

PUBLIC_DATA = tuple('data/' + name + '.json' for name in (
    'earlier', 'later', 'comparison', 'manifest', 'history',
    'proxy_audit', 'proxy_history', 'proxy_manifest', 'alerts',
    'alerts_manifest', 'b20_latest', 'b20_history', 'b20_manifest'))
ASSETS = {'web/assets/app.css': 'assets/app.css', 'web/assets/app.js': 'assets/app.js'}
MAX_FILE_BYTES = 10_000_000


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src') and value:
                self.links.append(value)
            if key == 'id' and value:
                if value in self.ids:
                    raise EvidenceError('DUPLICATE_HTML_ID: ' + value)
                self.ids.add(value)


def read_public(root, relative):
    path = root / relative
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise EvidenceError('SYMLINK_PUBLIC_INPUT: ' + relative)
    if not path.is_file() or path.stat().st_size > MAX_FILE_BYTES:
        raise EvidenceError('MISSING_OR_OVERSIZED_PUBLIC_INPUT: ' + relative)
    return path.read_bytes()


def validate_links(page, files):
    parser = Links()
    parser.feed(page)
    for value in parser.links:
        link = urlsplit(value)
        if link.scheme or link.netloc:
            if link.scheme not in ('https', 'mailto') or not link.scheme:
                raise EvidenceError('UNSAFE_LINK: ' + value)
            continue
        path = unquote(link.path)
        if path and path not in files:
            raise EvidenceError('UNPACKAGED_LOCAL_LINK: ' + value)
        if (not path or path == 'index.html') and link.fragment and unquote(link.fragment) not in parser.ids:
            raise EvidenceError('MISSING_FRAGMENT: ' + value)



def validate_reference(content):
    doc = json.loads(content)
    if not isinstance(doc, dict) or doc.get('schema_version') != reference_api.SCHEMA or doc.get('source_url') != reference_api.SOURCE or doc.get('chain_id') != 8453:
        raise EvidenceError('INVALID_REFERENCE_SOURCE')
    if doc.get('status') not in ('AVAILABLE', 'UNAVAILABLE'):
        raise EvidenceError('INVALID_REFERENCE_STATUS')
    allowed = {'schema_version', 'source_url', 'chain_id', 'status', 'captured_at_utc', 'attempted_at_utc', 'pages_fetched', 'assets', 'limitations', 'error_type', 'availability_note'}
    if set(doc) - allowed:
        raise EvidenceError('UNKNOWN_REFERENCE_FIELDS')
    for key in ('captured_at_utc', 'attempted_at_utc'):
        reference_api.timestamp(doc.get(key))
    if not doc.get('attempted_at_utc') or (doc['status'] == 'AVAILABLE' and not doc.get('captured_at_utc')):
        raise EvidenceError('MISSING_REFERENCE_TIME')
    assets = doc.get('assets')
    if not isinstance(assets, list) or len(assets) not in (0, 3) or (doc['status'] == 'AVAILABLE' and len(assets) != 3):
        raise EvidenceError('INVALID_REFERENCE_ASSETS')
    seen = set()
    fields = {'ticker', 'contract_address', 'status', 'decimals', 'total_supply_token_units', 'supply_field_present', 'supply_note', 'multiplier', 'nav_reference_value', 'nav_updated_at_utc', 'nav_currency'}
    for asset in assets:
        if not isinstance(asset, dict) or set(asset) - fields:
            raise EvidenceError('UNKNOWN_REFERENCE_ASSET_FIELDS')
        ticker = asset.get('ticker')
        if ticker not in reference_api.ASSETS or ticker in seen or asset.get('contract_address') != reference_api.ASSETS[ticker].lower():
            raise EvidenceError('INVALID_REFERENCE_ASSET')
        seen.add(ticker)
        if asset.get('status') not in ('AVAILABLE', 'NOT_RETURNED'):
            raise EvidenceError('INVALID_REFERENCE_ASSET_STATUS')
        if asset['status'] == 'AVAILABLE':
            dec = asset.get('decimals')
            if isinstance(dec, bool) or not isinstance(dec, int) or not 0 <= dec <= 36:
                raise EvidenceError('INVALID_REFERENCE_DECIMALS')
            for key in ('total_supply_token_units', 'multiplier', 'nav_reference_value'):
                value = asset.get(key)
                if value is not None:
                    if not isinstance(value, str) or len(value) > 200:
                        raise EvidenceError('INVALID_REFERENCE_NUMBER')
                    try:
                        reference_api.number(Decimal(value), 'multiplier' if key == 'multiplier' else key)
                    except InvalidOperation as exc:
                        raise EvidenceError('INVALID_REFERENCE_NUMBER') from exc
            reference_api.timestamp(asset.get('nav_updated_at_utc'))
            if asset.get('nav_currency') is not None or not isinstance(asset.get('supply_field_present'), bool):
                raise EvidenceError('INVALID_REFERENCE_METADATA')


def build(root, output):
    root = root.resolve()
    # Output must be a dedicated directory. Never replace source trees or symlinks.
    if output.is_symlink():
        raise EvidenceError('SYMLINK_OUTPUT')
    output = output.absolute()
    if output.name != '_site' or output.resolve() == root or root.is_relative_to(output.resolve()):
        raise EvidenceError('OUTPUT_MUST_BE_DEDICATED_SITE_DIRECTORY')
    payloads = {name: read_public(root, name) for name in PUBLIC_DATA}
    optional = root / 'data/reference_api.json'
    if optional.exists() or optional.is_symlink():
        content = read_public(root, 'data/reference_api.json')
        validate_reference(content)
        payloads['data/reference_api.json'] = content
    payloads['.nojekyll'] = read_public(root, '.nojekyll')
    payloads.update({dest: read_public(root, src) for src, dest in ASSETS.items()})
    # Validate the copied snapshot, avoiding source changes during validation/build.
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.equity-build-', dir=output.parent) as temporary:
        stage = Path(temporary) / 'site'
        stage.mkdir()
        for name, content in payloads.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        (stage / 'index.html').write_bytes(read_public(root, 'index.html'))
        refresh_site.refresh(stage, check_only=True)
        proxy_monitor.refresh_proxy(stage, check_only=True)
        event_review.generate(stage, check_only=True)
        b20_history.process(stage, check_only=True)
        core, proxies, digests = event_review.inputs(stage)
        b20 = b20_history.load_existing(stage, core)
        for name, block in (('PROXY', proxies[-1]['block']), ('B20', b20[-1]['block'])):
            if any(block.get(key) != core[-1]['block'][key] for key in ('number', 'hash')):
                raise EvidenceError(name + '_NOT_PINNED_TO_LATEST_CORE')
        expected_comparison = json.loads(refresh_site.build_outputs(core)['data/comparison.json'])
        if json.loads(payloads['data/comparison.json']) != expected_comparison:
            raise EvidenceError('COMPARISON_SEMANTIC_MISMATCH')
        if json.loads(payloads['data/alerts.json']) != event_review.build(core, proxies, digests):
            raise EvidenceError('ALERT_SEMANTIC_MISMATCH')
        from engine.dashboard import render_dashboard
        page = render_dashboard(stage)
        if not isinstance(page, str) or '<html' not in page or '</html>' not in page:
            raise EvidenceError('INVALID_RENDERED_PAGE')
        payloads['index.html'] = page.encode('utf-8')
        validate_links(page, payloads)
        (stage / 'index.html').write_bytes(payloads['index.html'])
        backup = Path(temporary) / 'previous'
        if output.exists():
            if not output.is_dir():
                raise EvidenceError('OUTPUT_NOT_DIRECTORY')
            os.replace(output, backup)
        try:
            os.replace(stage, output)
        except OSError:
            if backup.exists():
                os.replace(backup, output)
            raise
    return {'mode': 'OFFLINE_PRODUCTION_BUILD', 'output': str(output),
            'file_count': len(payloads), 'bytes': sum(map(len, payloads.values())),
            'sha256': {name: hashlib.sha256(content).hexdigest() for name, content in sorted(payloads.items())}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site-root', type=Path, default=BASE)
    parser.add_argument('--output', type=Path, default=BASE / '_site')
    args = parser.parse_args(argv)
    try:
        print(json.dumps(build(args.site_root, args.output), indent=2))
        return 0
    except (EvidenceError, OSError, ValueError, TypeError, KeyError) as exc:
        print(f'BUILD_STOPPED_NO_DEPLOYMENT: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
