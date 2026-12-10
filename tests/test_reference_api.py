import json
from pathlib import Path
import tempfile
import unittest
from scripts import reference_api as api

ADDRESS = next(iter(api.ASSETS.values()))

def body(**kwargs):
    row = {'contract_address': ADDRESS, 'decimals': 18, **kwargs}
    return json.dumps({'tokens': [row]}).encode()

class ReferenceTests(unittest.TestCase):
    def test_exponent_expansion_is_bounded(self):
        for value in ('1e-1000000000', '0e1000000000'):
            raw = ('{"tokens":[{"contract_address":"' + ADDRESS + '","decimals":18,"nav_price":' + value + '}]}').encode()
            with self.subTest(value=value), self.assertRaises(api.ReferenceError):
                api.collect(lambda url: raw)
    def test_decimal_precision_and_nullable_nav(self):
        raw = ('{"tokens":[{"contract_address":"' + ADDRESS + '","decimals":18,"total_supply":1234567890.123456789,"multiplier":1.000000000000000001}]}').encode()
        asset = api.collect(lambda url: raw)['assets'][0]
        self.assertEqual(asset['total_supply_token_units'], '1234567890.123456789')
        self.assertEqual(asset['multiplier'], '1.000000000000000001')
        self.assertIsNone(asset['nav_reference_value'])
        self.assertIsNone(asset['nav_updated_at_utc'])

    def test_missing_and_null_do_not_become_zero(self):
        for raw in (body(), body(total_supply=None, nav_price=None)):
            self.assertIsNone(api.collect(lambda url: raw)['assets'][0]['total_supply_token_units'])
        self.assertEqual(api.collect(lambda url: body(total_supply=0))['assets'][0]['total_supply_token_units'], '0')

    def test_pagination_and_address_filter(self):
        urls = []
        def get(url):
            urls.append(url)
            return b'{"tokens":[],"next_page_token":"a&b"}' if len(urls) == 1 else body()
        self.assertEqual(api.collect(get)['pages_fetched'], 2)
        self.assertIn('page_token=a%26b', urls[1])
        self.assertEqual(api.collect(lambda url: b'{"tokens":[]}')['assets'][0]['status'], 'NOT_RETURNED')

    def test_bounds_and_malformed(self):
        bad = [b'no', b'[]', b'{"tokens":null}', b'x' * (api.MAX_BYTES + 1), body(total_supply=-1), body(multiplier=0), body(nav_price=True), body(nav_price_updated_at='2026-01-01')]
        for raw in bad:
            with self.subTest(raw=raw[:60]), self.assertRaises(api.ReferenceError):
                api.collect(lambda url: raw)
        with self.assertRaises(api.ReferenceError):
            api.collect(lambda url: b'{"tokens":[],"next_page_token":"same"}')
        count = [0]
        def endless(url):
            count[0] += 1
            return json.dumps({'tokens': [], 'next_page_token': str(count[0])}).encode()
        with self.assertRaises(api.ReferenceError):
            api.collect(endless)
        self.assertEqual(count[0], api.MAX_PAGES)

    def test_outage_preserves_last_success_timestamp(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'reference.json'
            initial = api.refresh(path, lambda url: body(total_supply=12))
            def timeout(url):
                raise TimeoutError('never expose URL credentials')
            failed = api.refresh(path, timeout)
            self.assertEqual(failed['status'], 'UNAVAILABLE')
            self.assertEqual(failed['captured_at_utc'], initial['captured_at_utc'])
            self.assertEqual(failed['assets'], initial['assets'])
            self.assertNotIn('credentials', path.read_text())
            recovered = api.refresh(path, lambda url: body(total_supply=13))
            self.assertEqual(recovered['status'], 'AVAILABLE')
            self.assertNotIn('error_type', recovered)

if __name__ == '__main__':
    unittest.main()
