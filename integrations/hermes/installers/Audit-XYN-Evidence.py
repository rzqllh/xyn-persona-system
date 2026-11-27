#!/usr/bin/env python3
"""Offline read-only verification of XYN local execution metadata; never echo model text or owner task."""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import sys

PASS = {'PASS', 'PASS_WITH_LIMITATIONS'}
PROFILES = {
    'xyn-13-test': 'Rinne',
    'xyn-14-aud': 'Reika',
    '13_xyn_rinne-tester': 'Rinne',
    '14_xyn_reika-auditor': 'Reika',
}


def summarize(data: dict) -> dict:
    result = {'run_id': str(data.get('run_id',''))[:20], 'status': 'NOT_VERIFIED',
              'execution': data.get('mode', 'UNKNOWN'), 'reviewers': [], 'qa': '0/0',
              'reasons': []}
    if data.get('state') != 'COMPLETED' or data.get('mode') != 'DIRECT_PROFILE':
        result['reasons'].append('This run is not a completed specialist orchestration.')
        return result
    items = data.get('specialists')
    counts = data.get('verification')
    if not isinstance(items, list) or not 1 <= len(items) <= 3 or not isinstance(counts, dict):
        result['reasons'].append('Malformed specialist list or QA counters.')
        return result
    for item in items:
        if not isinstance(item, dict):
            result['reasons'].append('Malformed contributor.')
            continue
        profile = item.get('profile')
        is_rinne_maker = profile in ('xyn-13-test', '13_xyn_rinne-tester')
        expected_reviewers = {'xyn-14-aud', '14_xyn_reika-auditor'} if is_rinne_maker else {'xyn-13-test', '13_xyn_rinne-tester'}
        qa_prof = item.get('qa_profile')
        verdict = item.get('qa_verdict')
        detail = str(item.get('qa_detail') or '').strip()
        normalized = None
        for raw_line in detail.strip().splitlines()[:4]:
            first = raw_line.strip()
            if not first or re.fullmatch(r'```(?:text|markdown)?', first, re.I):
                continue
            first = re.sub(r'^#{1,3}\s+', '', first)
            first = re.sub(r'^[-*]\s+', '', first)
            first = first.replace('**', '').replace('`', '').strip()
            normalized = re.fullmatch(r'(?:VERDICT|VONIS)\s*:\s*(PASS|PASS_WITH_LIMITATIONS)\.?', first, re.I)
            break
        if not (item.get('mode') == 'DIRECT_PROFILE' and item.get('status') == 'COMPLETED'
                and str(item.get('output') or '').strip()
                and qa_prof in expected_reviewers and item.get('qa_mode') == 'DIRECT_PROFILE'
                and verdict in PASS and normalized and normalized.group(1).upper() == verdict
                and len(' '.join([ln.strip() for ln in detail.splitlines() if ln.strip() and not ln.strip().startswith('```')][1:])) >= 12):
            result['reasons'].append(f'Contribution {profile} lacks consistent author and independent QA evidence.')
        result['reviewers'].append({'author': profile, 'reviewer': qa_prof, 'reviewer_name': PROFILES.get(qa_prof, 'QA'), 'verdict': verdict})
    result['qa'] = f"{counts.get('qa_accepted',0)}/{counts.get('qa_total',0)}"
    if (counts.get('qa_accepted') != len(items) or counts.get('qa_total') != len(items)
            or counts.get('specialists_completed') != len(items)
            or counts.get('specialists_total') != len(items)):
        result['reasons'].append('Aggregate counters disagree with individual QA.')
    if not str(data.get('controller', {}).get('final') or '').strip():
        result['reasons'].append('Controller final synthesis missing.')
    if not result['reasons']:
        result['status'] = 'EVIDENCE_CONSISTENT'
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--file', type=pathlib.Path, help='Existing local evidence JSON')
    group.add_argument('--latest', action='store_true', help='Inspect newest XynPersonaRuns trace')
    parser.add_argument('--directory', type=pathlib.Path, help='Local evidence directory')
    args = parser.parse_args(argv)
    try:
        path = args.file
        if args.latest:
            import os
            root = args.directory or pathlib.Path(os.environ.get('LOCALAPPDATA', str(pathlib.Path.home()))) / 'XynPersonaRuns'
            candidates = sorted(root.glob('xyn-*.json'), key=lambda p: p.stat().st_mtime, reverse=True)
            if not candidates:
                raise ValueError('No local traces available.')
            path = candidates[0]
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1_500_000:
            raise ValueError('Invalid evidence file.')
        data = json.loads(path.read_text('utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Evidence is not a JSON object.')
        result = summarize(data)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result['status'] == 'EVIDENCE_CONSISTENT' else 2
    except (OSError, ValueError, TypeError) as exc:
        print('XYN_AUDIT_BLOCKED: ' + type(exc).__name__, file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
