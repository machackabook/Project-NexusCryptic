import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('cryptic_universal', ROOT/'src/cryptic_universal.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class TestUniversal(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.old = os.environ.get('CRYPTIC_HOME')
        os.environ['CRYPTIC_HOME'] = str(Path(self.t.name)/'runtime')
        self.art = Path(self.t.name)/'sample.txt'
        self.art.write_text('real artifact content', encoding='utf-8')

    def tearDown(self):
        if self.old is None: os.environ.pop('CRYPTIC_HOME', None)
        else: os.environ['CRYPTIC_HOME'] = self.old
        self.t.cleanup()

    def test_profile_operator_override(self):
        mod.profile_set('chromebook','chromeos_android','Chromebook-ARC')
        self.assertEqual(mod.profile()['runtime'], 'chromeos_android')

    def test_invalid_profile_rejected(self):
        with self.assertRaises(ValueError): mod.profile_set('root','linux','invalid')

    def test_tdoc_linear_chain(self):
        a=mod.record_tdoc(self.art,'6.0.0','Initial','real source','declared','')
        self.art.write_text('second edition')
        b=mod.record_tdoc(self.art,'6.0.1','Successor','real source','declared','')
        with mod.connect() as cx: outcome=mod.verify(cx)
        self.assertEqual(outcome['entries'],2)
        self.assertNotEqual(a['entry_hash'],b['entry_hash'])

    def test_tdoc_tamper_rejected(self):
        mod.record_tdoc(self.art,'6.0.0','Initial','source','declared','')
        with mod.connect() as cx:
            cx.execute("UPDATE tdoc SET hash=? WHERE seq=1", ('0'*64,))
            with self.assertRaises(ValueError): mod.verify(cx)

    def test_verified_requires_evidence(self):
        with self.assertRaises(ValueError): mod.record_tdoc(self.art,'6.0.0','No proof','source','verified','')

    def test_router_never_assumes_online(self):
        self.assertEqual(mod.ROUTES['tailscale_ssh']['state'],'not_live_verified')
        self.assertEqual(mod.ROUTES['lan_pxe_imaging']['state'],'disabled')

    def test_diagnostics_do_not_claim_mount(self):
        d = mod.doctor()
        self.assertEqual(d['debug_apk'], 'not_built_by_this_script')
        self.assertEqual(d['routes']['enclave']['state'], 'not_mounted')

if __name__ == '__main__': unittest.main()