#!/usr/bin/env python3
"""Run actual V10 HTTP boot and original app events in the same loopback context."""
import argparse
from pathlib import Path
import subprocess
import sys

try:
    from .verify_runtime_v10 import running_application
except ImportError:
    from verify_runtime_v10 import running_application

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--port', type=int, default=0)
    parser.add_argument('--report', type=Path, help='Default: <root>/docs/qa/interactions-v10.json')
    args = parser.parse_args()
    root = args.root.resolve()
    with running_application(root, port=args.port) as (url, log):
        print(f'Original application HTTP server: {url}', flush=True)
        command = ['node', str(root / 'tools/verify_v10_interactions.mjs'), '--url', url]
        if args.report:
            command += ['--report', str(args.report.resolve())]
        result = subprocess.run(command, cwd=root, check=False)
        return result.returncode


if __name__ == '__main__':
    sys.exit(main())
