"""Read only pinned official-val metadata columns, not new audio or test scores."""
from common import *
import importlib.util
import sys
import pyarrow.parquet as pq


def main():
    ctx=launch('fetch-val64-parameters-headerfix',__file__,parameters={
        'columns':['id','meta'],'split':'official_val','expected_sources':64,
        'automatic_retries':0,'compressed_metadata_budget_bytes':200000000,
        'purpose':'C-oracle feasibility and alignment effect provenance',
        'new_methods_scored':False})
    guard=mutex('fetch-val64-parameters')
    spec=importlib.util.spec_from_file_location('v15_range_reader',Path('scripts/v15/listening_download_parquet_repair1.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    source=OUT/'kaggle-val64/spec.json'; rows=read(source)['rows']
    dest=OUT/'val64-parameters-headerfix';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        manifest=artifact(source),dataset=module.DATASET,revision=module.DATA_REV,
        transport_source=artifact('scripts/v15/listening_download_parquet_repair1.py')))
    log=[];budget={'used':0};done=[]
    try:
        for row in rows:
            stop();assert row['official_split']=='val'
            url=f'https://huggingface.co/datasets/{module.DATASET}/resolve/{module.DATA_REV}/{row["shard"]}'
            with module.RemoteFile(url,log,budget) as remote:
                parquet=pq.ParquetFile(remote,pre_buffer=False)
                start=0;group=None
                for i in range(parquet.num_row_groups):
                    count=parquet.metadata.row_group(i).num_rows
                    if start<=row['ordinal']<start+count:group=i;break
                    start+=count
                assert group is not None
                data=parquet.read_row_group(group,columns=['id','meta'],use_threads=False).slice(row['ordinal']-start,1).to_pylist()[0]
                assert data['id']==row['id'],'Pinned metadata identity mismatch'
                meta=json.loads(data['meta']) if isinstance(data['meta'],str) else data['meta']
                assert str(meta['source_id'])==row['source_id'] and meta['split']=='val'
                assert meta['prompt']==row['prompt']
                receipt=dict(sample_id=row['id'],source_id=row['source_id'],official_split='val',
                    dataset_revision=module.DATA_REV,shard=row['shard'],ordinal=row['ordinal'],
                    schema_names=parquet.schema_arrow.names,meta=meta)
            assert budget['used']<=ctx['parameters']['compressed_metadata_budget_bytes']
            path=dest/(row['id']+'.json');put(path,receipt);done.append(artifact(path))
            print(json.dumps(dict(completed=len(done),expected=len(rows),metadata_bytes=budget['used'],
                fields=sorted(meta) if len(done)==1 else None)),flush=True)
        result=dict(utc=now(),status='COMPLETE',samples=len(done),sources=len({r['source_id'] for r in rows}),
            metadata_bytes=budget['used'],records=done,audio_downloaded=False,new_methods_scored=False)
    except Exception as error:
        result=dict(utc=now(),status='BLOCKED',error_type=type(error).__name__,reason=redact(str(error)),
            completed=len(done),metadata_bytes=budget['used'],records=done,no_retry=True,new_methods_scored=False)
    put(dest/'transport.json',log);put(dest/'result.json',result)
    record(ctx,'v16_fetch_val64_parameters_headerfix',[dest/'intent.json',dest/'transport.json',dest/'result.json',*[r['path'] for r in done]],
        status=result['status'],split='official_val')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)


if __name__=='__main__':main()
