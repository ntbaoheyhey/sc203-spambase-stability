"""Read C1-174's two native score components through the registered VAL table entry point."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'), str(ROOT/'scripts/lanes/c3')]
from run_sonic_eval_v35 import SHARDS, stage_spec
from run_sonic_val_tables_v35 import fixture_inputs
from sonic_native_cache_v35 import BLEND_FREEZE, EVALUATION_ROSTER, NATIVE_SCORER, identity, read_aliased_x
from sonic_val_tables_v35 import evaluation_tables


def save(path, value):
    path.write_text(json.dumps(value))


class NativeAliasTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        self.paths = dict(cache_dir=folder, stage_path=folder/'stage.json', shared_path=folder/'shared.json',
                          blend_paths=[folder/'blend.json',folder/'blend.json'])
        self.roster,_,self.mix,self.voice = fixture_inputs(stage_spec(SHARDS)['rows'])
        self.vocal_endpoints=[]
        base = dict(role='held_out_for_design',version=1,scoring_support=[0,1320960])
        stage = dict(base,ref='owner/native',revision='revision',rows=[])
        shared = dict(base,dataset_revision='revision',stage_ref=stage['ref'],ref='owner/render',rows=[],
                      roster_sha256=EVALUATION_ROSTER)
        self.blend = dict(base,split='SONIC_VAL',freeze_commit=BLEND_FREEZE,dataset_revision='revision',
                          evaluation_roster_sha256=EVALUATION_ROSTER,rows=[],source_inputs={})
        scope = dict(role=base['role'],candidate='X',scorer_sha256=NATIVE_SCORER,roster_sha256=EVALUATION_ROSTER,
                     stage_ref=stage['ref'],revision='revision')
        self.status = dict(base,release='C1-174',recipe='fixture-recipe',population=scope,status='COMPLETE')
        self.records = []
        for mix in self.mix:
            if mix['arm'] != 'X':
                continue
            key = mix['row_id']
            labels = dict(row_id=key,source_id=mix['source_id'],status='READY')
            x = dict(ref=stage['ref'],path=f'{key}/X.flac',version=1,sha256=hashlib.sha256(key.encode()).hexdigest())
            native = dict(labels,x=x,c=dict(x,path=f'{key}/C.flac',sha256='c'*64))
            stage['rows'].append(native)
            released_x = dict(x,ref=shared['ref'],path='pr5/'+x['path'])
            released_s = dict(released_x,path='pr5/'+key+'/S.wav',sha256='e'*64)
            shared['rows'].append(dict(labels,x=released_x,s=released_s))
            self.blend['rows'].append(dict(labels,alias_of='X',alpha=1.,audio=released_x))
            self.blend['rows'].append(dict(labels,alias_of='S',alpha=0.,audio=released_s))
            self.blend['source_inputs'][key] = dict(x=released_x,s=released_s)
            mix.update(audio_sha256=released_x['sha256'],clean_sha256=native['c']['sha256'])
            next(r for r in self.mix if r['arm']=='S' and r['row_id']==key).update(
                audio_sha256=released_s['sha256'],clean_sha256=native['c']['sha256'])
            for r in self.voice:
                if r['row_id']==key and r['arm'] in ('X','S'):
                    r.update(audio_sha256=(released_x if r['arm']=='X' else released_s)['sha256'],clean_sha256=native['c']['sha256'])
            for model in {r['separator'] for r in self.voice}:
                nodes={r['arm']:r['d_to_C'] for r in self.voice if r['row_id']==key and r['separator']==model}
                self.vocal_endpoints.append(dict(row_id=key,source_id=mix['source_id'],separator=model,reference='z(C)',
                    d_X_C=nodes['X'],d_S_C=nodes['S'],input_sha256=dict(x=x['sha256'],s=released_s['sha256'],c=native['c']['sha256'])))
            for part,fields in [('pq',['pq']),('fidelity',['mel_ssim','mmsnr'])]:
                self.records.append(dict(row_id=key,arm='X',component=part,values={k:mix[k] for k in fields},
                                         input_identity=identity(native,scope),recipe=self.status['recipe']))
        save(self.paths['stage_path'],stage)
        digest = hashlib.sha256(self.paths['stage_path'].read_bytes()).hexdigest()
        shared['stage_sha256'] = scope['stage_sha256'] = digest
        save(self.paths['shared_path'],shared)
        self.persist()

    def persist(self):
        folder = self.paths['cache_dir']
        save(folder/'status.json',self.status)
        save(self.paths['blend_paths'][0],self.blend)
        (folder/'records.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in self.records))

    def test_private_component_layout_preserves_full_matched_table(self):
        options = dict(faults=('dark',),analyses=('mixture',),draws=101)
        expected = evaluation_tables(self.roster,mixture=self.mix,**options)
        self.records.extend(self.records[:2])
        self.persist()
        other_arms = [r for r in self.mix if r['arm']!='X']
        result = evaluation_tables(self.roster,mixture=other_arms,native_x_batches=[self.paths],**options)
        self.assertEqual(result,expected)
        self.assertEqual(len(read_aliased_x(**self.paths)),3)

    def test_conflicting_checkpoint_and_unrelated_clean_reference(self):
        self.records.append(dict(self.records[0],values={'pq':987.}))
        self.persist()
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            read_aliased_x(**self.paths)
        self.records.pop()
        self.records[0]['input_identity']['c']['sha256'] = '5'*64
        self.persist()
        with self.assertRaisesRegex(ValueError,'identity'):
            read_aliased_x(**self.paths)

    def test_missing_component_preserves_other_rows_and_complete_claim_is_checked(self):
        row = self.records.pop()
        self.persist()
        with self.assertRaisesRegex(ValueError,'lacks'):
            read_aliased_x(**self.paths)
        self.status['status'] = 'PARTIAL'
        self.persist()
        returned = {r['row_id']:r for r in read_aliased_x(**self.paths)}
        self.assertNotIn('mmsnr',returned[row['row_id']])
        self.assertTrue(all('pq' in r for r in returned.values()))

    def test_rejects_another_blend_input_or_selection_role(self):
        self.blend['rows'][0]['audio'] = dict(self.blend['rows'][0]['audio'],path='different.flac')
        self.persist()
        with self.assertRaisesRegex(ValueError,'original staged'):
            read_aliased_x(**self.paths)
        self.blend['role'] = 'separator_selection'
        self.persist()
        with self.assertRaisesRegex(ValueError,'evaluation blend'):
            read_aliased_x(**self.paths)

    def test_method_reuses_two_vocal_aliases_without_requiring_other_quartet_distances(self):
        model=self.vocal_endpoints[0]['separator']
        options=dict(faults=('dark',),separators=(model,),analyses=('vocal',),draws=49)
        expected=evaluation_tables(self.roster,mixture=self.mix,vocal=self.voice,**options)
        inputs=dict(mixture=[r for r in self.mix if r['arm']!='X'],
                    vocal=[r for r in self.voice if r['arm'] not in ('X','S')],
                    localisation=self.vocal_endpoints,native_x_batches=[self.paths])
        actual=evaluation_tables(self.roster,**inputs,**options)
        self.assertEqual(actual,expected)
        self.vocal_endpoints[0]['input_sha256']['s']='7'*64
        with self.assertRaisesRegex(ValueError,'Localisation waveform'):
            evaluation_tables(self.roster,**inputs,**options)

    def test_scored_S_enters_method_table_only_after_its_alias_is_released(self):
        removed=self.blend['rows'].pop(1)
        self.persist()
        options=dict(mixture=[r for r in self.mix if r['arm']!='X'],native_x_batches=[self.paths],
                     faults=('dark',),analyses=('mixture',),draws=51)
        table=evaluation_tables(self.roster,**options)
        self.assertEqual(table['matched'][0]['n_variants'],2)
        row=next(r for r in table['membership'] if r['row_id']==removed['row_id'])
        self.assertIn('MISSING_REGISTERED_S_ALIAS',row['reason'])
        self.blend['rows'].append(removed)
        self.persist()
        next(r for r in options['mixture'] if r['arm']=='S')['audio_sha256']='6'*64
        with self.assertRaisesRegex(ValueError,'Mixture S differs'):
            evaluation_tables(self.roster,**options)

    def test_extended_pack_reuses_original_bytes_without_the_old_mount(self):
        from sonic_val_private_tables_v35 import write_alias_pack
        from run_sonic_val_analysis_v35 import ALIAS_PACK_PREFIX, bind_alias_pack
        from unittest.mock import patch

        root = self.paths['cache_dir']
        old_ref, new_ref = 'other/old', 'other/new'
        old_raw, new_raw = [json.dumps({'kernel_ref': ref}).encode() for ref in (old_ref, new_ref)]
        old_sha, new_sha = [hashlib.sha256(raw).hexdigest() for raw in (old_raw, new_raw)]
        first_root, next_root = root/'first', root/'next'
        for directory, ref, raw in ((first_root, old_ref, old_raw), (next_root, new_ref, new_raw)):
            path = directory/ref/'c4-val-blend/manifest.json'
            path.parent.mkdir(parents=True)
            path.write_bytes(raw)
        parent_ref = 'owner/' + ALIAS_PACK_PREFIX + 'original-r1'
        parent = next_root/parent_ref/'val_aliases'
        write_alias_pack(first_root, parent, dict(ref=parent_ref, alias_sources={old_ref: old_sha}))

        sources = {old_ref: old_sha, new_ref: new_sha}
        spec = dict(ref='owner/' + ALIAS_PACK_PREFIX + 'extended-r1', alias_sources=sources)
        refs = set(sources)
        with patch('run_sonic_val_analysis_v35.guard'):
            bind_alias_pack(parent/'index.json', sources, spec, refs)
        self.assertEqual(refs, {parent_ref, new_ref})
        self.assertFalse((next_root/old_ref).exists())
        out = root/'extended'
        write_alias_pack(next_root, out, spec)
        index = json.loads((out/'index.json').read_bytes())
        self.assertEqual(index['manifest_sha256'], sources)
        self.assertEqual(index['source_pack'], spec['alias_pack'])
        self.assertEqual((out/'manifests'/(old_sha + '.json')).read_bytes(), old_raw)
        self.assertEqual((out/'manifests'/(new_sha + '.json')).read_bytes(), new_raw)

        (parent/'manifests'/(old_sha + '.json')).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Original C4 manifest differs'):
            write_alias_pack(next_root, root/'bad', spec)
        with patch('run_sonic_val_analysis_v35.guard'), self.assertRaisesRegex(ValueError, 'separate private'):
            bind_alias_pack(parent/'index.json', sources, dict(ref=parent_ref), set(sources))

    def test_embedded_stage_and_pr5_use_original_bytes_and_keep_score_mounts(self):
        from run_sonic_val_analysis_v35 import embed_native_manifests
        from sonic_val_private_tables_v35 import native_paths
        root = self.paths['cache_dir']
        collected, mounted = root / 'collected', root / 'mounts'
        descriptor = dict(cache='owner/cache', stage='owner/stage', shared='owner/pr5',
                          blends=['producer/blend'], version=1, metadata_sha256={})
        metadata = {}
        for role in ('stage', 'shared'):
            ref = descriptor[role]
            path = collected / ref.split('/')[1] / 'manifest.json'
            path.parent.mkdir(parents=True)
            raw = (json.dumps({'ref': ref, 'label': 'giọng'}, ensure_ascii=False) + '\r\n').encode()
            path.write_bytes(raw)
            metadata[ref] = raw
            descriptor['metadata_sha256'][ref] = hashlib.sha256(raw).hexdigest()
        for ref, relative in [('owner/cache', 'val_native_scores/status.json'),
                              ('producer/blend', 'c4-val-blend/manifest.json')]:
            path = mounted / ref / relative
            path.parent.mkdir(parents=True)
            path.write_bytes(b'{}')
            descriptor['metadata_sha256'][ref] = hashlib.sha256(b'{}').hexdigest()
        spec = dict(native_x=[descriptor], streams=[{'ref': 'owner/original-scores'}])
        refs = set(descriptor['metadata_sha256']) | {'owner/original-scores'}
        embed_native_manifests(spec, refs, root=collected)
        self.assertEqual(refs, {'owner/cache', 'producer/blend', 'owner/original-scores'})
        staging = root / 'staging'
        staging.mkdir()
        paths = native_paths(mounted, descriptor, native_text=spec['native_manifest_text'], staging=staging)
        self.assertEqual(paths['stage_path'].read_bytes(), metadata['owner/stage'])
        self.assertEqual(paths['shared_path'].read_bytes(), metadata['owner/pr5'])
        self.assertEqual(paths['cache_dir'], mounted / 'owner/cache/val_native_scores')
        spec['native_manifest_text']['owner/pr5'] += ' '
        with self.assertRaisesRegex(ValueError, 'differ from the published'):
            native_paths(mounted, descriptor, native_text=spec['native_manifest_text'], staging=staging)
        (collected / 'stage/manifest.json').write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError, 'differs from the published descriptor'):
            embed_native_manifests(spec, refs, root=collected)

    def test_score_pack_preserves_original_files_and_only_replaces_requested_mixture_mounts(self):
        from unittest.mock import patch
        from run_sonic_val_analysis_v35 import ANALYSIS_SHA, EVALUATION_SHA, bind_score_pack, score_pack_spec
        from sonic_val_private_tables_v35 import MIXTURE_STREAM, SCORE_FILES, packed_score_paths, write_score_pack
        folder = self.paths['cache_dir']
        original, mounted, local = folder / 'original', folder / 'mounted', folder / 'local'
        source = 'owner/sc203-c3-v34-val-assess-mix-example'
        table = 'owner/sc203-c3-v34-val-tables-mix-example'
        pack = 'owner/sc203-c3-v34-val-tables-scores-example'
        stream = dict(kind='mixture', ref=source, path=MIXTURE_STREAM)
        statuses = {
            table: dict(ref=table, status='COMPLETE', role='held_out_for_design', inputs=[stream],
                        execution_manifest_sha256=EVALUATION_SHA, analysis_manifest_sha256=ANALYSIS_SHA),
            source: dict(population=dict(ref=source, role='held_out_for_design'), recipe='fixture',
                         kind='mix', numeric_values_released=False)}
        for ref, relative in [(table, 'val_tables'), (source, 'val_method_scores')]:
            dest = original / ref / relative
            dest.mkdir(parents=True)
            save(dest / 'status.json', statuses[ref])
            mirror = local / ref.split('/')[1]
            mirror.mkdir(parents=True)
            (mirror / 'status.json').write_bytes((dest / 'status.json').read_bytes())
        files = original / source / 'val_method_scores'
        save(files / 'result.json', statuses[source])
        (files / 'mixture.jsonl').write_bytes(b'{"row_id":"fixture","pq":1.25}\n')
        (files / 'records.jsonl').write_bytes(b'{"component":"pq"}\n')
        dest = mounted / pack / 'val_score_pack'
        private = lambda ref: dict(private=True, version=1, source_sha256='a'*64)
        with patch('run_sonic_val_analysis_v35.guard'):
            producer = score_pack_spec(pack, table, private, root=local)
            write_score_pack(original, dest, producer)
            direct = 'owner/new'
            inputs = [stream, dict(stream, ref=direct)]
            spec, refs = dict(ref='owner/table', streams=inputs), {source, direct}
            bind_score_pack(dest / 'index.json', spec, refs, root=local)
        self.assertEqual(refs, {pack, direct})
        self.assertEqual(spec['streams'], inputs)
        paths = packed_score_paths(mounted, spec['score_pack'], inputs)
        self.assertEqual(set(paths), {source})
        for name in SCORE_FILES:
            self.assertEqual(paths[source].with_name(name).read_bytes(), (files/name).read_bytes())
        index = json.loads((dest / 'index.json').read_bytes())
        self.assertEqual(set(index['sources'][source]['files']), set(SCORE_FILES))
        paths[source].with_name('records.jsonl').write_bytes(b'{}\n')
        with self.assertRaisesRegex(ValueError, 'original hashes'):
            packed_score_paths(mounted, spec['score_pack'], inputs)
        with patch('run_sonic_val_analysis_v35.guard'), self.assertRaisesRegex(ValueError, 'private version-one'):
            score_pack_spec(pack, table, lambda ref: dict(private=False, version=1), root=local)
        index['source_table']['status_sha256'] = '0' * 64
        save(dest / 'index.json', index)
        with patch('run_sonic_val_analysis_v35.guard'), self.assertRaisesRegex(ValueError, 'source table input list'):
            bind_score_pack(dest / 'index.json', spec, refs, root=local)

    def test_private_mounts_match_descriptor_digests(self):
        from sonic_val_private_tables_v35 import native_paths, packed_alias_paths, write_alias_pack
        root=self.paths['cache_dir']/'input'
        refs=dict(cache='owner/cache',stage='owner/stage',shared='owner/pr5',blends=['other/blend'],version=1)
        objects={'owner/cache':'val_native_scores/status.json','owner/stage':'val_eval_stage/manifest.json',
                 'owner/pr5':'val_eval_pr5/manifest.json','other/blend':'c4-val-blend/manifest.json'}
        hashes={}
        for ref,path in objects.items():
            dest=root/ref/path
            dest.parent.mkdir(parents=True)
            dest.write_text(json.dumps({'kernel_ref':ref}))
            hashes[ref]=hashlib.sha256(dest.read_bytes()).hexdigest()
        refs['metadata_sha256']=hashes
        self.assertEqual(native_paths(root,refs)['shared_path'],root/'owner/pr5/val_eval_pr5/manifest.json')
        pack_ref = 'owner/pack'
        pack = root / pack_ref / 'val_aliases'
        digest = hashes['other/blend']
        write_alias_pack(root, pack, dict(ref=pack_ref, alias_sources={'other/blend':digest}))
        index = pack / 'index.json'
        locator = dict(ref=pack_ref, version=1, sha256=hashlib.sha256(index.read_bytes()).hexdigest())
        paths = packed_alias_paths(root, locator)
        copy = pack / 'manifests' / (digest + '.json')
        self.assertEqual(native_paths(root, refs, paths)['blend_paths'], [copy])
        self.assertEqual(copy.read_bytes(), (root/'other/blend/c4-val-blend/manifest.json').read_bytes())
        copy.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'original VAL releases differ'):
            native_paths(root, refs, paths)
        with self.assertRaisesRegex(ValueError, 'index differs'):
            packed_alias_paths(root, dict(locator, sha256='0'*64))
        (root/'other/blend/c4-val-blend/manifest.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'differ from the published'):
            native_paths(root,refs)

    def test_excluded_native_alias_and_reused_localisation_cannot_enter_tables(self):
        excluded=dict(self.roster[0],source_id='1879672',row_id='1879672_deg1')
        def export(roster,extra_mix=(),extra_voice=(),extra_loc=()):
            return evaluation_tables(roster,mixture=[*self.mix,*extra_mix],vocal=[*self.voice,*extra_voice],
                                     localisation=[*self.vocal_endpoints,*extra_loc],native_x_batches=[self.paths],
                                     faults=('dark',),separators=('htdemucs',),draws=11)
        expected=export(self.roster)
        key,sid=excluded['row_id'],excluded['source_id']
        stage=json.loads(self.paths['stage_path'].read_bytes())
        stage['rows'].append(dict(stage['rows'][0],row_id=key,source_id=sid))
        save(self.paths['stage_path'],stage)
        digest=hashlib.sha256(self.paths['stage_path'].read_bytes()).hexdigest()
        self.status['population']['stage_sha256']=digest
        save(self.paths['cache_dir']/'status.json',self.status)
        shared=json.loads(self.paths['shared_path'].read_bytes())
        shared.update(stage_sha256=digest)
        shared['rows'].append(dict(shared['rows'][0],row_id=key,source_id=sid))
        save(self.paths['shared_path'],shared)
        for record in self.blend['rows'][:2]:
            self.blend['rows'].append(dict(record,row_id=key,source_id=sid,alias_of='excluded-test'))
        save(self.paths['blend_paths'][0],self.blend)
        extra=lambda r:dict(r,row_id=key,source_id=sid)
        actual=export([*self.roster,excluded],[extra(r) for r in self.mix[:2]],
                      [extra(self.voice[0])],[extra(self.vocal_endpoints[0])])
        self.assertEqual(expected,actual)

    def identity_reproduction(self):
        """C1-184: both scalar checkpoints agree locally; the cross-stream identities still have to match."""
        from sonic_val_private_tables_v35 import verify_method_checkpoint
        from sonic_val_tables_v35 import H,MODELS,write_registered_tables

        target='1234846_deg2';model=MODELS[0];second=MODELS[1]
        mixture=[dict(r,audio_ref='mixture-producer/file',clean_ref='mixture-clean/file') for r in self.mix if r['arm']!='X']
        original=[dict(r,audio_ref='vocal-producer/file',clean_ref='vocal-clean/file') for r in self.voice
                  if r['separator']==model and r['arm'] not in ('X','S')]
        other=[dict(r) for r in self.voice if r['separator']==second and r['arm'] not in ('X','S')]
        folder=self.paths['cache_dir']
        def checkpoint(name,rows,kind):
            raw=[]
            for row in rows:
                identity=dict(role='held_out_for_design',source_id=row['source_id'],support=[0,1320960],
                              c=dict(ref=row.get('clean_ref','clean'),sha256=row['clean_sha256']),
                              audio=dict(ref=row.get('audio_ref','audio'),sha256=row['audio_sha256']))
                parts=({'pq':{'pq':row['pq']},'fidelity':{k:row[k] for k in ('mel_ssim','mmsnr')}} if kind=='mixture'
                       else {row['separator']:dict(distance=row['d_to_C'],distance_k4=row['d_to_C'])})
                for component,values in parts.items():
                    raw.append(dict(row_id=row['row_id'],arm=row['arm'],component=component,values=values,
                                    recipe='synthetic',input_identity=identity))
            path=folder/(name+'.jsonl')
            path.write_text(''.join(json.dumps(r)+'\n' for r in raw))
            return verify_method_checkpoint(path,rows,dict(recipe='synthetic',n_complete=len(raw)),kind)
        checked_mix=checkpoint('original-mix',mixture,'mixture')
        self.assertEqual(checked_mix,96)
        checked_other=checkpoint('original-second',other,'vocal')
        self.assertEqual(checked_other,45)
        cases={}
        points={}
        arguments=[('control',None,None),('removed',H,'remove')]
        arguments.extend((arm+'_'+field,arm,field) for arm in (H,'BLEND_025') for field in ('audio_sha256','clean_sha256'))
        for label,arm,field in arguments:
            primary=[dict(r) for r in original]
            if arm:
                row=next(r for r in primary if r['row_id']==target and r['arm']==arm)
                if field=='remove':
                    primary.remove(row)
                else:
                    row[field]='9'*64
            checked=checkpoint('original-primary',primary,'vocal')
            table=write_registered_tables(folder/label,self.roster,mixture=mixture,vocal=[*primary,*other],
                                          localisation=self.vocal_endpoints,native_x_batches=[self.paths],
                                          analyses=('mixture','vocal'),faults=('dark',),separators=(model,second),draws=17)
            cell=next(r for r in table['matched'] if r['separator']==model)
            member=next(r for r in table['membership'] if r['separator']==model and r['row_id']==target)
            comparison=next(r for r in table['matched'] if r['separator']==second)
            mix=next(r for r in table['matched'] if r['separator'] is None)
            self.assertEqual((comparison['n_tracks'],comparison['n_variants'],mix['n_variants']),(2,3,3))
            self.assertEqual((cell['n_tracks'],cell['n_variants'],member['weight']),(2,3,.25) if label=='control' else (2,2,0.))
            if field not in (None,'remove'):
                self.assertIn('IDENTITY_MISMATCH '+arm+'.'+field,member['reason'])
                self.assertEqual(checked,45)
            points[label]=[cell[k] for k in ('matching_pq','hc1_endpoint','alpha_roots','oriented_effect','n_cross','ci95_low','ci95_high')]
            cases[label]=dict(primary_model=model,n_tracks=cell['n_tracks'],n_variants=cell['n_variants'],
                              row_weight=member['weight'],synthetic_pq=cell['matching_pq'],n_cross=cell['n_cross'],
                              original_mix_components=checked_mix,original_vocal_components=checked,
                              other_separator_variants=comparison['n_variants'],mixture_variants=mix['n_variants'],reason=member['reason'])
        for label in cases:
            if label not in ('control','removed'):
                self.assertEqual(points[label],points['removed'])
        return dict(scope='SYNTHETIC C1-184; registered row IDs and artificial measurements only',
                    measured_outcomes_read=0,target_row=target,draws=17,cases=cases)

    def test_cross_stream_identity_before_matched_vocal_pq(self):
        self.identity_reproduction()

    def test_partial_retry_cannot_lend_its_identity_to_an_unidentified_scalar(self):
        from sonic_val_tables_v35 import H,MODELS
        model=MODELS[0];key='1234846_deg2'
        mix=[dict(r) for r in self.mix];row=next(r for r in mix if r['row_id']==key and r['arm']==H)
        identified=dict(row)
        del row['clean_sha256']
        only_fidelity=dict(identified,pq=None,reason='no PQ in this attempt')
        options=dict(vocal=self.voice,faults=('dark',),separators=(model,),analyses=('vocal',),draws=17)
        for order in ([*mix,only_fidelity],[only_fidelity,*mix]):
            table=evaluation_tables(self.roster,mixture=order,**options)
            self.assertEqual(table['matched'][0]['n_variants'],2)
            row_status=next(r for r in table['membership'] if r['row_id']==key)
            self.assertIn('MISSING_IDENTITY '+H+'.clean_sha256',row_status['reason'])
        complete=evaluation_tables(self.roster,mixture=[*mix,only_fidelity,identified],**options)
        self.assertEqual(complete['matched'][0]['n_variants'],3)


if __name__=='__main__':
    unittest.main()
