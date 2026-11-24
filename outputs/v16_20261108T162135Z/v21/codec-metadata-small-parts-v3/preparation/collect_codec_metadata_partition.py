"""Use the unchanged original metadata importer for a smaller completed transport."""
import argparse
from pathlib import Path
import collect_codec_metadata_archives as original

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part',choices=['3','4'])
    args=parser.parse_args()
    original.ROOT=original.BASE.parent/'v21/codec-metadata-archive-v2'
    original.EXPORT=original.BASE/('codec-metadata-part'+args.part+'-v3')
    original.collect()
