"""Reproduce the two independent overnight, native solver corpora.

Run from any directory with Python 3:
 python audit_render_corpus.py --campaign 1 > corpus1.jsonl
 python audit_render_corpus.py --campaign 2 > corpus2.jsonl

The samples stratify known suit length, honour count and rotations.
They are diagnostic, not exhaustive. All probabilities use the unchanged
engine, and the complete returned proof/strategy payload is retained for
browser/render tests and independent policy checks.
"""
import argparse
import concurrent.futures
import json
import random
import time
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine

RANKS = 'ARDVX98765432'

def corpus(campaign):
    if campaign == 1:
        seed, lengths, repetitions, rotations = 291226, range(5, 11), 12, 36
    else:
        seed, lengths, repetitions, rotations = 291227, range(6, 9), 48, 64
    rng = random.Random(seed)
    seen, pairs = set(), []
    def norm(cards): return ''.join(sorted(cards, key=RANKS.index)) or '-'
    def add(a, b):
        p = norm(a), norm(b)
        if p not in seen:
            seen.add(p)
            pairs.append(p)
    for length in lengths:
        for honours in range(1, min(4, length)+1):
            for _ in range(repetitions):
                cards = rng.sample(list('ARDV'), honours)
                cards += rng.sample(list('X98765432'), length-honours)
                rng.shuffle(cards)
                n = rng.randrange(1, length)
                add(cards[:n], cards[n:])
    for a, b in pairs[:rotations]:
        add(b if b != '-' else '', a if a != '-' else '')
    return pairs

def solve(pair):
    start = time.monotonic()
    try:
        a, b = pair
        result = json.loads(engine.web_call(json.dumps({'action': 'combination', 'n': a, 's': b})))
        return {'input': [a,b], 'elapsed': round(time.monotonic()-start, 3), 'status': result['status'], 'body': result['body']}
    except Exception as exc:
        return {'input': pair, 'error': str(exc)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--campaign', type=int, choices=[1, 2], default=1)
    parser.add_argument('--workers', type=int, default=4, choices=range(1, 9))
    args = parser.parse_args()
    pairs = corpus(args.campaign)
    print('TOTAL', len(pairs), flush=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for row in pool.map(solve, pairs):
            print('RESULT '+json.dumps(row, ensure_ascii=False), flush=True)
