#!/usr/bin/env python3
"""Export a standalone static dashboard with its generated catalogue and PDFs."""
import argparse, shutil, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_catalog import ROOT, build

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',nargs='?',default=str(ROOT/'dist'))
    args=parser.parse_args();target=Path(args.destination).resolve()
    if target.exists() and any(target.iterdir()):parser.error('Destination must be empty; existing files are never overwritten.')
    if target==ROOT or target==ROOT/'web' or ROOT.is_relative_to(target):parser.error('Choose a separate export directory.')
    build(ROOT);shutil.copytree(ROOT/'web',target,dirs_exist_ok=True)
    print('Static dashboard written:',target)
    print('Serve over HTTP with any static web server. No runtime API or CDN is needed.')
if __name__=='__main__':main()
