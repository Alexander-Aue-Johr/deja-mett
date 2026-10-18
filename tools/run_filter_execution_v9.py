#!/usr/bin/env python3
"""Start the actual app and its HTTP/event audit in the same execution context."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=('initial', 'final'), default='final')
    parser.add_argument('--port', type=int, default=0,
                        help='0 chooses an available local port automatically')
    args = parser.parse_args()
    starter = subprocess.Popen(
        [sys.executable, '-u', 'start.py', '--no-browser', '--port', str(args.port)],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding='utf-8', errors='replace',
    )
    try:
        url = None
        for line in starter.stdout:
            print(line, end='', flush=True)
            if line.startswith('Dashboard:'):
                url = line.split(':', 1)[1].strip()
                break
        if not url:
            raise RuntimeError('Application starter did not reach its HTTP-serving state.')
        result = subprocess.run(
            ['node', 'tools/verify_filter_execution_v9.mjs', '--url', url,
             '--stage', args.stage], cwd=ROOT, check=False,
        )
        return result.returncode
    finally:
        starter.terminate()
        try:
            starter.wait(timeout=10)
        except subprocess.TimeoutExpired:
            starter.kill()
            starter.wait()


if __name__ == '__main__':
    sys.exit(main())
