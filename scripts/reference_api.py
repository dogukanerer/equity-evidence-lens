#!/usr/bin/env python3
"""Bounded official stock reference snapshot. No trades, keys or arbitrary URLs."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'engine'))
from stock_integrity import ASSETS

SOURCE = 'https://api.coinbase.com/v1/tokenized-stocks'
MAX_BYTES = 1_000_000
MAX_PAGES = 8
SCHEMA = 'equity-reference-api-1'

class ReferenceError(ValueError):
    pass

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ReferenceError('REDIRECT_DENIED')


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def fetch(url):
    request = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': 'EquityEvidenceLens/1.0'})
    with urllib.request.build_opener(NoRedirect).open(request, timeout=7) as response:
        if response.status != 200:
            raise ReferenceError('HTTP_STATUS')
        return response.read(MAX_BYTES + 1)


def number(value, field):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
        raise ReferenceError('BAD_NUMBER:' + field)
    value = Decimal(value)
    if not value.is_finite() or value < 0 or value > Decimal('1e100') or (field == 'multiplier' and value == 0):
        raise ReferenceError('BAD_NUMBER:' + field)
    # A short JSON exponent such as 1e-1000000000 must not expand to gigabytes.
    if abs(value.as_tuple().exponent) > 128 or len(value.as_tuple().digits) > 256:
        raise ReferenceError('NUMBER_PRECISION_LIMIT:' + field)
    return format(value, 'f')


def timestamp(value):
    if value is None:
        return None
    if not isinstance(value, str) or len(value) > 40:
        raise ReferenceError('BAD_TIMESTAMP')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if parsed.utcoffset() is None:
            raise ValueError()
        return parsed.astimezone(timezone.utc).isoformat()
    except ValueError as exc:
        raise ReferenceError('BAD_TIMESTAMP') from exc


def collect(transport=None):
    get = transport or fetch
    found, cursors = {}, set()
    cursor = None
    allowed = {address.lower(): ticker for ticker, address in ASSETS.items()}
    for page in range(MAX_PAGES):
        query = {'page_size': '100', 'include_zero_supply': 'true'}
        if cursor is not None:
            query['page_token'] = cursor
        raw = get(SOURCE + '?' + urllib.parse.urlencode(query))
        if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
            raise ReferenceError('RESPONSE_SIZE_OR_TYPE')
        try:
            doc = json.loads(raw, parse_float=Decimal, parse_constant=lambda x: (_ for _ in ()).throw(ReferenceError('NONFINITE_JSON')))
        except (ValueError, UnicodeError) as exc:
            raise ReferenceError('INVALID_JSON') from exc
        if not isinstance(doc, dict) or not isinstance(doc.get('tokens'), list) or len(doc['tokens']) > 500:
            raise ReferenceError('BAD_ENVELOPE')
        for row in doc['tokens']:
            if not isinstance(row, dict) or not isinstance(row.get('contract_address'), str):
                raise ReferenceError('BAD_TOKEN')
            address = row['contract_address'].lower()
            if address not in allowed:
                continue
            if address in found:
                raise ReferenceError('DUPLICATE_ASSET')
            dec = row.get('decimals')
            if isinstance(dec, bool) or not isinstance(dec, int) or not 0 <= dec <= 36:
                raise ReferenceError('BAD_DECIMALS')
            found[address] = {
                'ticker': allowed[address], 'contract_address': address, 'status': 'AVAILABLE',
                'decimals': dec,
                'total_supply_token_units': number(row.get('total_supply'), 'total_supply'),
                'supply_field_present': 'total_supply' in row,
                'supply_note': 'Omitted supply can mean API default zero; null is not an observed RPC value.',
                'multiplier': number(row.get('multiplier'), 'multiplier'),
                'nav_reference_value': number(row.get('nav_price'), 'nav_price'),
                'nav_updated_at_utc': timestamp(row.get('nav_price_updated_at')),
                'nav_currency': None,
            }
        cursor = doc.get('next_page_token')
        if cursor is None:
            break
        if not isinstance(cursor, str) or not cursor or len(cursor) > 2048 or cursor in cursors:
            raise ReferenceError('BAD_OR_REPEATED_CURSOR')
        cursors.add(cursor)
    else:
        raise ReferenceError('PAGE_LIMIT')
    assets = [found.get(address.lower(), {'ticker': ticker, 'contract_address': address.lower(), 'status': 'NOT_RETURNED'}) for ticker, address in ASSETS.items()]
    now = utc_now()
    return {'schema_version': SCHEMA, 'source_url': SOURCE, 'chain_id': 8453,
            'status': 'AVAILABLE', 'captured_at_utc': now, 'attempted_at_utc': now,
            'pages_fetched': page + 1, 'assets': assets,
            'limitations': ['API retrieval is not pinned to the RPC block; differences may reflect timing.',
                           'Supply is decimal-normalized token units, not reserve proof.',
                           'NAV is a reference value, not an execution price; currency is not supplied by this schema.',
                           'Missing NAV or timestamp is unavailable, never a usable zero price.']}


def refresh(path, transport=None):
    path = Path(path)
    try:
        result = collect(transport)
    except Exception as exc:
        previous = None
        if path.exists():
            try:
                candidate = json.loads(path.read_text())
                if candidate.get('schema_version') == SCHEMA and candidate.get('source_url') == SOURCE:
                    previous = candidate
            except (ValueError, AttributeError):
                pass
        result = previous or {'schema_version': SCHEMA, 'source_url': SOURCE, 'chain_id': 8453, 'captured_at_utc': None, 'assets': []}
        result.update(status='UNAVAILABLE', attempted_at_utc=utc_now(), error_type=type(exc).__name__,
                      availability_note='Refresh failed. Retained assets, if any, are historical; captured_at_utc is unchanged.')
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    temp.replace(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default=str(ROOT / 'data/reference_api.json'))
    args = parser.parse_args()
    result = refresh(args.output)
    print(json.dumps({'status': result['status'], 'captured_at_utc': result['captured_at_utc']}))
    return 0  # Optional source failure is recorded rather than replacing RPC evidence.

if __name__ == '__main__':
    sys.exit(main())
