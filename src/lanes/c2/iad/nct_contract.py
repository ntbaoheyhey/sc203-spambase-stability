"""Metadata contract for C3's native overlapping SonicMaster latent chunks."""
from pathlib import Path

HOP = 2048
SHAPE = [2, 64, 645]
STARTS = [0, 880640]
VALID = [1320960, 442360]
SUPPORT = [0, 1320960]
PR5_HELPER_SHA = '203076095061775920f80de43e3bcc34ef8637f71fb28db54277f00a8de35fcb'


def validate_record(record, item, *, split, split_lock_sha256, contract_sha256):
    if split not in ('POOL_TRAIN', 'DEV_FIT') or record['split'] != split:
        raise ValueError('C2 cannot consume a protected or different latent split')
    if record['inner_split'] != 'train' or record['engine'] != 'SM5_PR5_FP32':
        raise ValueError('Expected canonical TRAIN SM5 PR5 FP32 release')
    for key in ('row_id', 'source_id', 'split'):
        if record[key] != item[key]:
            raise ValueError('Latent release identity mismatch: '+key)
    if (record['split_lock_sha256'] != split_lock_sha256
            or record['contract_sha256'] != contract_sha256):
        raise ValueError('Latent split/contract pin mismatch')
    if (record['latent_shape'] != SHAPE or record['latent_dtype'] != 'float32'
            or record['starts'] != STARTS or record['valid_samples'] != VALID
            or record['score_support'] != SUPPORT or record['input_frames'] != 1323000
            or record['chunk_samples'] != 1320960 or record['overlap_samples'] != 440320
            or record['sample_rate'] != 44100 or record['seed'] != 0
            or record['author_export'] != 'PCM_16' or record['internal_export'] != 'FLOAT'):
        raise ValueError('Latent native geometry/precision/export mismatch')
    helper='src/lanes/c3/latent/vendor/SM5/fullsong_chunking.py'
    if record['source_hashes'].get(helper) != PR5_HELPER_SHA:
        raise ValueError('Unexpected PR5 chunking implementation')
    files={entry['name']:entry for entry in record['files']}
    if len(files)!=len(record['files']) or not {'C.flac','X.flac','latents.npz','S.wav','S_FLOAT.wav','Cv_FLOAT.wav'}<=set(files):
        raise ValueError('Incomplete or duplicate latent release files')
    for name,entry in files.items():
        if Path(name).name!=name or name in ('','.','..') or entry['bytes']<=0:
            raise ValueError('Invalid latent release filename/size')
        if len(entry['sha256'])!=64 or set(entry['sha256'])-set('0123456789abcdef'):
            raise ValueError('Invalid latent release SHA256')
    for role in ('C','X'):
        if files[role+'.flac']['sha256'] != record[role+'_flac_sha256']:
            raise ValueError('Latent reference file hash mismatch')
    return files


def crop_counts(record, frames):
    """Count native, unpadded windows per original chunk, without flattening."""
    if not isinstance(frames,int) or frames<=0:
        raise ValueError('Positive integer crop length required')
    end=record['score_support'][1]
    counts=[max(0,min(valid,end-start)//HOP-frames+1)
            for start,valid in zip(record['starts'],record['valid_samples'])]
    if not sum(counts):
        raise ValueError('No eligible full native latent window')
    return counts
