import json
import pathlib
import unittest
P=pathlib.Path(__file__).resolve().parents[1]
class ManifestTests(unittest.TestCase):
    def test_manifest_references(self):
        m=json.loads((P/'docs/LINEAGE_MANIFEST.json').read_text())
        self.assertEqual(m['current_version'], '6.0.1')
        self.assertEqual(len(m['predecessors']), 6)
        for p in m['additive_new_files']:
            self.assertTrue((P/p).exists(),p)
    def test_tdoc_template_mandatory(self):
        s=(P/'docs/TDOC_CANONICAL_V6.md').read_text()
        for word in ('artifact_sha256','parent_hash','evidence_gate','device:', 'rollback:'):
            self.assertIn(word,s)
    def test_no_privileged_apk_permissions(self):
        s=(P/'android/app/src/main/AndroidManifest.xml').read_text()
        self.assertNotIn('uses-permission',s)
        self.assertIn('android:exported="true"',s)
if __name__=='__main__':unittest.main()