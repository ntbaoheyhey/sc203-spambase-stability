import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.lanes.c3.ext_inputs_v35 import TERMS, USAGE, index_sources


class ExternalInputs(unittest.TestCase):
    def test_only_eligible_crops_are_opened_and_credited(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)/'c3-v33-ext-clean'
            root.mkdir()
            items=[]
            rights=[]
            overlap=[]
            for i in range(3):
                sid=f'EXT_MUSDBHQ_{i}'
                title=f'Artist - Track {i}'
                licensed=(i!=1)
                rights.append(dict(source_id=sid,track=title,catalog_source='MedleyDB' if licensed else 'DSD',
                                   catalog_license='CC BY-NC-SA' if licensed else 'Restricted',
                                   research_terms=TERMS if licensed else 'CONTRIBUTOR_RESEARCH_TERMS_UNCONFIRMED',
                                   status='CATALOG_MATCH' if licensed else 'CHECK_TRACK_TERMS',terms_url='terms',
                                   catalog_url='catalog',upstream_stem_note='bleed' if i==2 else '',errata_url=''))
                overlap.append(dict(source_id=sid,track=title,title_matches=int(i==2)))
                digest='uncollected'
                if licensed:
                    folder=root/'items'/sid
                    folder.mkdir(parents=True)
                    files=[]
                    for role in ('C','VOCAL_TRUE'):
                        (folder/(role+'.wav')).write_bytes(b'fixture')
                        files.append(dict(role=role,name=role+'.wav',bytes=7,sha256=role,pcm_float32_sha256=role))
                    record=dict(source_id=sid,title=title,split='EXT',usage=USAGE,vocal_reference_kind='original_stem',
                                frames=1323000,sample_rate=44100,channels=2,crop_start=100+i,original_frames=2000000,
                                crop_seed=i,seed=20261120,artifact_gain_or_alignment_fit=False,degradation_generated=False,files=files)
                    raw=json.dumps(record).encode()
                    (folder/'record.json').write_bytes(raw)
                    digest=hashlib.sha256(raw).hexdigest()
                items.append(dict(source_id=sid,title=title,record_sha256=digest))
            (root/'result.json').write_text(json.dumps(dict(status='COMPLETE',split='EXT',usage=USAGE,n_requested=3,
                ineligible=[],items=items,degradation_calls=0,model_calls=0,metric_calls=0)))
            spec=dict(stage='owner/stage',register_commit='rights',artist_commit='artists',rights=rights,overlap=overlap,
                      crop_records={r['source_id']:r['record_sha256'] for r in items},
                      candidates=[dict(source_id=items[2]['source_id'],ext_track=items[2]['title'],train_id='1',
                                       interpretation='DIFFERENT_NORMALIZED_ARTIST')])
            rows,summary=index_sources(spec,root)
            self.assertEqual([r['source_id'] for r in rows],[items[0]['source_id'],items[2]['source_id']])
            self.assertEqual((summary['n_eligible'],summary['n_original_vocals'],summary['n_pending_terms']),(2,2,1))
            self.assertEqual((summary['credited_artists'],summary['credited_artists_with_multiple_tracks']),(1,1))
            self.assertEqual((summary['total_input_seconds'],summary['title_overlap_sources'],summary['title_overlap_candidates']),(60,1,1))
            self.assertEqual(summary['upstream_stem_notes'],[items[2]['title']])
            self.assertEqual(rows[0]['vocal_path'],'c3-v33-ext-clean/items/EXT_MUSDBHQ_0/VOCAL_TRUE.wav')
            self.assertEqual(rows[0]['crop_stop_frame_exclusive'],1323100)
            spec['crop_records'][items[0]['source_id']]='changed'
            with self.assertRaises(ValueError):
                index_sources(spec,root)
