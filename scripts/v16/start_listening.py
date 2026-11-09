"""Verify the delivered kit and start a local preview or operator-enabled session."""
import argparse
import http.server
import json
from pathlib import Path

from common import artifact, read, sha, stop
from listening_server import handler_for


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collect', action='store_true', help='Save anonymous real ratings locally')
    parser.add_argument('--port', type=int, default=8766)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    stop()
    receipt = read('docs/v16/listening_kit/delivery-qa.json')
    if receipt['status'] != 'PASS':
        raise ValueError('Delivered technical QA must pass')
    for pin in (receipt['public_files'], receipt['private_mapping'], receipt['private_loudness'],
                receipt['server'], receipt['schema'], *receipt['evidence']):
        if artifact(pin['path']) != pin:
            raise ValueError('Delivery evidence changed: ' + pin['path'])
    inventory = read(receipt['public_files']['path'])
    root = Path(receipt['root'])
    expected = {r['path']: r['sha256'] for r in inventory['files']}
    actual = {p.as_posix(): sha(p) for p in (root / 'public').rglob('*') if p.is_file()}
    if actual != expected or any(p.is_symlink() for p in (root / 'public').rglob('*')):
        raise ValueError('Public files differ from the delivered kit')
    contract = read(receipt['private_mapping']['path'])
    handler = handler_for(root / 'public', root / 'responses', contract, collect=args.collect)
    if args.verify_only:
        print(json.dumps(dict(status='PASS', files=len(expected), audio_files=receipt['audio_files'])))
        return
    http.server.ThreadingHTTPServer.request_queue_size = 64
    server = http.server.ThreadingHTTPServer(('127.0.0.1', args.port), handler)
    print(f'http://127.0.0.1:{server.server_port}/?config=sc203_training_vi.yaml', flush=True)
    print('Collection enabled; anonymous responses stay local.' if args.collect else
          'Preview only; scores will not be saved. Restart with --collect for a real session.', flush=True)
    try:
        server.serve_forever(poll_interval=.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
