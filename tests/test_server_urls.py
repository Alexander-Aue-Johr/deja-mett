import ast
import json
from pathlib import Path
import tempfile
import unittest
from start import normalize_public_url, resolved_within, feedback_cluster_registry
from tools.review_feedback import FeedbackStore
ROOT=Path(__file__).resolve().parents[1]

class CompatibilityTests(unittest.TestCase):
    def test_public_url_keeps_prefix(self):
        self.assertEqual(normalize_public_url('https://example.org/deja-mett'),'https://example.org/deja-mett/')
        self.assertEqual(normalize_public_url('https://example.org/'),'https://example.org/')
    def test_public_url_rejects_unsafe_parts(self):
        for url in ['https://u:p@example.org/','https://example.org/a?b=2','https://example.org/#x','https://example.org/../a','https://example.org/%2e%2e/a','javascript:hi','https://example.org:abc/','https://example.org/a\\b','https://example.org/a\nb','https://example.org//other']:
            with self.subTest(url=url),self.assertRaises(ValueError):normalize_public_url(url)
    def test_containment_covers_equal_child_and_sibling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'web';root.mkdir()
            self.assertTrue(resolved_within(root,root));self.assertTrue(resolved_within(root/'child',root));self.assertFalse(resolved_within(Path(tmp)/'web2',root))
    def test_containment_resolves_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'web';root.mkdir();(Path(tmp)/'link').symlink_to(root,target_is_directory=True)
            self.assertTrue(resolved_within(Path(tmp)/'link'/'comments.json',root))
    def test_compatibility_helpers_do_not_use_new_path_method(self):
        for f in ['start.py','tools/review_feedback.py']:
            text=(ROOT/f).read_text(encoding='utf-8');ast.parse(text,feature_version=(3,8));self.assertNotIn('.is_relative_to(',text)
    def test_registry_includes_only_visible_clusters_and_two_aliases(self):
        review=json.loads((ROOT/'web/data/canonical/review/assignment-review.json').read_text(encoding='utf-8'));ids,aliases=feedback_cluster_registry(review)
        self.assertEqual(len(ids),109);self.assertEqual(len(aliases),2);self.assertNotIn('no_match--gras--partial_title',ids)
    def test_old_registry_is_still_accepted(self):
        ids,aliases=feedback_cluster_registry({'groups':[{'codes':[{'clusters':[{'id':'old'}]}]}]});self.assertEqual(ids,['old']);self.assertEqual(aliases,{})

class AliasTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'comments.json';self.old='old';self.key='a'*64
        self.base={'cluster_id':'old','writer_key':self.key,'author':'Alex','comment':'Erste Fassung','revision':0}
        store=FeedbackStore(self.path,['old']);store.save(self.base);store.save(dict(self.base,author='Alex A.',comment='Zweite Fassung',revision=1))
        self.before=json.loads(self.path.read_text(encoding='utf-8'));self.bytes=self.path.read_bytes()
        self.store=FeedbackStore(self.path,['left','right'],{'left':'old','right':'old'})
    def tearDown(self):self.tmp.cleanup()
    def test_get_exposes_both_successors_without_rewriting_file(self):
        obj=self.store.current(self.key);self.assertEqual(set(obj['clusters']),{'left','right'});self.assertEqual(self.bytes,self.path.read_bytes());self.assertNotIn('history',json.dumps(obj));self.assertNotIn('inherited',json.dumps(obj))
        for v in obj['clusters'].values():self.assertEqual(v[0]['revision'],2);self.assertEqual(v[0]['author'],'Alex A.')
    def test_save_preserves_authors_timestamps_history_and_old_cluster(self):
        result=self.store.save(dict(self.base,cluster_id='left',revision=2,comment='Nur linker Teil'))
        self.assertEqual(result['revision'],3);raw=json.loads(self.path.read_text(encoding='utf-8'));writer=self.store.writer_id(self.key)
        self.assertEqual(raw['clusters']['old'],self.before['clusters']['old']);self.assertEqual(raw['clusters']['right'][writer]['history'],self.before['clusters']['old'][writer]['history'])
        self.assertEqual(raw['clusters']['left'][writer]['history'][-1],self.before['clusters']['old'][writer]['current'])
    def test_new_cluster_edits_are_never_replaced_by_legacy_copy(self):
        self.store.save(dict(self.base,cluster_id='left',revision=2,comment='Eigener Text'))
        fresh=FeedbackStore(self.path,['left','right'],{'left':'old','right':'old'}).current(self.key)
        self.assertEqual(fresh['clusters']['left'][0]['comment'],'Eigener Text');self.assertEqual(fresh['clusters']['right'][0]['comment'],'Zweite Fassung')

if __name__=='__main__':unittest.main()
