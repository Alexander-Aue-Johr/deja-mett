#!/usr/bin/env python3
"""Run real HTTP boot and original developer/Changelog handlers with explicit DOM fixtures.

Run this after other starter-based QA in the same root has completed: start.py
builds a shared disposable catalogue. Parent and client share one loopback context.
"""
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
    parser.add_argument('--report', type=Path, help='Default: <root>/docs/qa/interactions-v10-1.json')
    args = parser.parse_args()
    root = args.root.resolve()
    with running_application(root, port=args.port) as (url, _log):
        print(f'Original application HTTP server: {url}', flush=True)
        command = ['node', str(root / 'tools/verify_v10_1_interactions.mjs'), '--url', url]
        if args.report:
            command += ['--report', str(args.report.resolve())]
        return subprocess.run(command, cwd=root, check=False).returncode


if __name__ == '__main__':
    sys.exit(main())
