"""Use the audited private-cache transport for original metadata only."""
from pathlib import Path
import sys

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'scripts/v20', 'scripts/v16']
import private_cache_lq

assert len(sys.argv) == 2 and sys.argv[1] in ('upload', 'verify', 'grant')
private_cache_lq.ROOT = Path('outputs/v16_20261108T162135Z/v22/blend-metadata-transport-v1')
private_cache_lq.OWNER = 'lquangnhtt'
private_cache_lq.REF = 'lquangnhtt/sc203-v22-original-dev-metadata-20261111'

if __name__ == '__main__':
    private_cache_lq.main()
