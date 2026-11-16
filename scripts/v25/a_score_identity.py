"""Validate score provenance and resolve only projection-locked reuse aliases."""
from copy import deepcopy


def verified_rows(current, entries, expected, aliases=()):
    """Validate the original identity before applying any alias; never rescore."""
    indexed = {(r['config_id'], r['item_id']): r for r in entries}
    assert len(indexed) == len(entries) == len(current), 'Score coverage mismatch'
    alias_map = {(r['from_config_id'], r['item_id']): r for r in aliases}
    assert len(alias_map) == len(aliases), 'Duplicate alias'
    seen = set()
    result = []
    for original in current:
        row = deepcopy(original)
        key = (row['config_id'], row['item_id'])
        assert key not in seen and key in indexed, 'Duplicate or unknown scored output'
        seen.add(key)
        item, entry = expected[row['item_id']], indexed[key]
        assert row['source_id'] == item['source_id']
        assert row['audio_sha256'] == entry['sha256'] and row['params'] == entry['params']
        assert row['attributes'] == item['specifics']
        assert row['group'] == item['group'] and row['vocal_class'] == item['vocal_class']
        if key in alias_map:
            alias = alias_map[key]
            assert row['audio_sha256'] == alias['sha256'] and row['params'] == alias['params']
            row['inference_config_id'] = row.get('inference_config_id', row['config_id'])
            row['score_config_id'] = row['config_id']
            row['config_id'] = alias['to_config_id']
        result.append(row)
    assert set(alias_map) <= seen, 'Unused or missing alias'
    assert len({(r['config_id'], r['source_id']) for r in result}) == len(result), 'Alias collision'
    return result


def projection_aliases(entries, projection):
    """The four already-scored pilot rows may map only to an exact locked reuse."""
    assert len(entries) == len({r['item_id'] for r in entries}) == 4
    matches = [config for config in projection['configs']
               if len(config['reused']) == len(entries) and all(
                   entry['params'] == config['params'] and
                   config['reused'].get(entry['item_id'], {}).get('sha256') == entry['sha256']
                   for entry in entries)]
    assert len(matches) == 1, 'Pilot must match one projection config by params and waveform SHA'
    config = matches[0]
    aliases = []
    for entry in entries:
        reused = config['reused'].get(entry['item_id'])
        assert reused and reused['sha256'] == entry['sha256']
        assert entry['params'] == config['params']
        aliases.append(dict(from_config_id=entry['config_id'], item_id=entry['item_id'],
                            to_config_id=config['id'], sha256=entry['sha256'], params=entry['params']))
    assert len(aliases) == len(config['reused']) == 4
    return aliases
