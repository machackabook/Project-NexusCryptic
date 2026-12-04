import importlib.util
import json
from pathlib import Path
import time
import uuid
import tempfile
import unittest

PATH = Path(__file__).resolve().parents[1] / 'src' / 'cryptic_route_v5_5.py'
spec = importlib.util.spec_from_file_location('cryptic_route_v5_5', PATH)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class TestCrypticRoute(unittest.TestCase):
    def packet(self):
        now = int(time.time())
        obj = dict(version='5.4', id=str(uuid.uuid4()), origin='chromebook', target='samsung',
                   kind='note', payload='document handoff', created=now,
                   expires=now + 600, hops=0, max_hops=2)
        obj['sha256'] = m.sha(m.canonical(obj))
        return obj

    def test_valid_data_only_packet(self):
        p = self.packet()
        self.assertEqual(m.scan_packet(m.canonical(p))['id'], p['id'])

    def test_tamper_rejected(self):
        p = self.packet()
        p['payload'] = 'changed'
        with self.assertRaises(ValueError):
            m.scan_packet(m.canonical(p))

    def test_unknown_extra_keys_rejected(self):
        p = self.packet()
        p['command'] = 'echo unsafe'
        with self.assertRaises(ValueError):
            m.scan_packet(m.canonical(p))

    def test_expired_rejected(self):
        p = self.packet()
        p['expires'] = int(time.time()) - 1
        p['sha256'] = m.sha(m.canonical({k:v for k,v in p.items() if k != 'sha256'}))
        with self.assertRaises(ValueError):
            m.scan_packet(m.canonical(p))

    def test_ledger_tamper_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'audit.jsonl'
            ev = dict(action='test', at='2026-10-08T00:00:00Z', summary='verified', prev='0' * 64)
            ev['hash'] = m.sha(m.canonical(ev))
            path.write_text(json.dumps(ev) + '\n')
            self.assertEqual(m.verify_ledger(path)[0], 1)
            ev['summary'] = 'altered'
            path.write_text(json.dumps(ev) + '\n')
            with self.assertRaises(ValueError):
                m.verify_ledger(path)

if __name__ == '__main__':
    unittest.main()