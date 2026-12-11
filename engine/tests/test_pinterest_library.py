"""Collection metadata must not reset approvals or loosen source eligibility."""
import copy
import csv
import hashlib
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from footage.config import read_json, write_json
from pinterest_library import register, refresh, archive_download, apply_collection_metadata


class PinterestLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.library = Path(self.temp.name)
        self.media = self.library / 'approved/source.mp4'
        self.media.parent.mkdir()
        self.media.write_bytes(b'Archived test bytes; not production source footage')
        self.sha = hashlib.sha256(self.media.read_bytes()).hexdigest()
        self.md5 = hashlib.md5(self.media.read_bytes()).hexdigest()
        self.entry = dict(path=str(self.media), md5=self.md5, sha256=self.sha,
            candidate=dict(source_id='user_supplied:stable', width=720, height=1280,
                           duration=7.5, source_url=''), quality_score=89,
            approved_in=[dict(project='Song', shot_id='S01')],
            usage_history=[dict(project='Song', publication_id='delivery:Song')])
        write_json(self.library / 'approved/index.json', dict(entries={self.sha: self.entry}))

    def test_register_is_idempotent_and_preserves_identity_and_usage(self):
        first = register(self.sha, 'Moon balcony', ['night', 'moon'], library=self.library)
        again = register(self.sha, 'Moon balcony', ['night', 'moon'], library=self.library)
        self.assertEqual(first, again)
        updated = read_json(self.library / 'approved/index.json')['entries'][self.sha]
        for field in ['path', 'approved_in', 'usage_history', 'quality_score']:
            self.assertEqual(updated[field], self.entry[field])
        self.assertEqual(updated['candidate']['source_id'], 'user_supplied:stable')
        self.assertEqual(updated['candidate']['width'], 720)
        self.assertIsNone(again['entries'][self.sha]['pin_url'])
        alias = self.library / 'pinterest' / again['entries'][self.sha]['file']
        self.assertEqual(alias.read_bytes(), self.media.read_bytes())

    def test_unknown_source_cannot_enter_collection(self):
        before = (self.library / 'approved/index.json').read_bytes()
        with self.assertRaises(ValueError):
            register('0' * 64, 'Unknown', [], library=self.library)
        self.assertEqual(before, (self.library / 'approved/index.json').read_bytes())
        self.assertFalse((self.library / 'pinterest/catalog.json').exists())

    def test_refresh_inherits_later_recorded_uses(self):
        register(self.sha, 'Moon balcony', ['moon'], library=self.library)
        index = read_json(self.library / 'approved/index.json')
        later = dict(project='LaterSong', publication_id='delivery:LaterSong')
        index['entries'][self.sha]['usage_history'].append(later)
        write_json(self.library / 'approved/index.json', index)
        updated = refresh(self.library)
        self.assertIn(later, updated['entries'][self.sha]['usage_history'])

    def test_rebuild_overlay_preserves_path_and_does_not_invent_source_url(self):
        collection = register(self.sha, 'Moon balcony', ['night', 'moon'], library=self.library)
        rows = [dict(md5=self.md5, file='stable/old.mp4', source='', tags='existing',
                     status='candidate', used_in=''),
                dict(md5='other', file='unrelated.mp4', source='', tags='', status='candidate', used_in='')]
        original = copy.deepcopy(rows[1])
        apply_collection_metadata(rows, collection)
        apply_collection_metadata(rows, collection)
        self.assertEqual(rows[0]['file'], 'stable/old.mp4')
        self.assertEqual(rows[0]['source'], '')
        self.assertEqual(rows[0]['tags'].count('Pinterest'), 1)
        self.assertEqual(rows[0]['used_in'], 'Song #S01 DELIVERY')
        self.assertEqual(rows[1], original)

    @patch('pinterest_library.probe', return_value=dict(width=720, height=1280, duration=5.0))
    def test_archive_unreviewed_keeps_approval_index_unchanged_and_copies_bytes(self, probe):
        source = self.library / 'new_download.mp4'
        source.write_bytes(b'Unreviewed candidate bytes')
        before = (self.library / 'approved/index.json').read_bytes()
        collection = archive_download(source, 'Rainy street', ['rain'], library=self.library)
        self.assertEqual(before, (self.library / 'approved/index.json').read_bytes())
        entry = next(iter(collection['entries'].values()))
        self.assertEqual(entry['review_status'], 'ARCHIVED_UNREVIEWED')
        self.assertEqual(entry['approved_in'], [])
        self.assertEqual(entry['usage_history'], [])
        archive = self.library / 'pinterest' / entry['file']
        source.write_bytes(b'Later changes to the download')
        self.assertEqual(archive.read_bytes(), b'Unreviewed candidate bytes')

    @patch('pinterest_library.probe', return_value=dict(width=234, height=416, duration=5.0))
    def test_archive_deduplicates_and_refresh_does_not_invent_approval(self, probe):
        source = self.library / 'new_download.mp4'
        source.write_bytes(b'Low resolution unreviewed fixture')
        first = archive_download(source, 'Window moon', ['moon'], library=self.library)
        second = archive_download(source, 'Different label', ['night'], library=self.library)
        self.assertEqual(len(second['entries']), 1)
        entry = next(iter(refresh(self.library)['entries'].values()))
        self.assertEqual(entry['title'], 'Window moon')
        self.assertEqual(entry['native_size'], '234x416')
        self.assertEqual(entry['review_status'], 'ARCHIVED_UNREVIEWED')
        self.assertEqual(entry['approved_in'], [])

    @patch('pinterest_library.probe', return_value=dict(width=720, height=1280, duration=5.0))
    def test_unreviewed_archive_is_a_discoverable_candidate_without_replacing_old_rows(self, probe):
        old = dict(theme='old', file='old/keep.mp4', what='Existing clip', status='candidate',
            used_in='', size='1080x1920', seconds='8.0', source='', author='', licence='',
            search='existing', tags='existing', from_song='', md5='old-md5')
        catalog = self.library / 'catalog.csv'
        with catalog.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(old))
            writer.writeheader()
            writer.writerow(old)
        source = self.library / 'download.mp4'
        source.write_bytes(b'New candidate for main catalog')
        archive_download(source, 'Rain', ['rain'], library=self.library)
        refresh(self.library)
        with catalog.open(encoding='utf-8', newline='') as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], old)
        self.assertEqual(rows[1]['status'], 'candidate')
        self.assertEqual(rows[1]['used_in'], '')
        self.assertTrue((self.library / rows[1]['file']).exists())


if __name__ == '__main__':
    unittest.main()
