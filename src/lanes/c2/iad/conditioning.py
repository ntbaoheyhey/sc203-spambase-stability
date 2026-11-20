"""Select the input of the existing encoder-to-decoder adapters."""
from collections import defaultdict
import random

SOURCES = ('x', 's_reencode', 'shuffled')
SHUFFLE_SEED = 20333


def validate_condition(source, latent_source, no_x, *, training=False, checkpoint_source=None):
    if source not in SOURCES or (source != 'x' and (latent_source != 'sonic' or no_x)):
        raise ValueError('Attribution controls require practical Sonic latents and the IAD adapter')
    if training and source == 'shuffled':
        raise ValueError('Shuffled conditioning is inference-only')
    if checkpoint_source is not None and checkpoint_source != ('x' if source == 'shuffled' else source):
        raise ValueError('Requested condition is incompatible with the training checkpoint')


def shuffled_donors(rows, seed):
    """One seeded source cycle per native length profile; pair corresponding variants."""
    by_source = defaultdict(list)
    ids = set()
    for row in rows:
        if row['c3_record']['split'] != 'DEV_FIT' or row['row_id'] in ids:
            raise ValueError('Donor pool must contain unique DEV_FIT variants')
        ids.add(row['row_id'])
        by_source[str(row['source_id'])].append(row)
    groups = defaultdict(list)
    for source in sorted(by_source):
        variants = by_source[source]
        variants.sort(key=lambda row: row['row_id'])
        lengths = tuple(row['degraded']['frames'] for row in variants)
        groups[lengths].append(source)
    rng = random.Random(seed)
    donors = {}
    for lengths in sorted(groups):
        sources = groups[lengths]
        if len(sources) < 2:
            raise ValueError('Need two distinct sources with matching native lengths')
        rng.shuffle(sources)
        for i, source in enumerate(sources):
            other = sources[(i + 1) % len(sources)]
            for target, donor in zip(by_source[source], by_source[other]):
                donors[target['row_id']] = donor
    return donors
