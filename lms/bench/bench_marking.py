#!/usr/bin/env python3
"""Benchmark local models as rubric markers (standard library only; runs on the server host).

  python3 bench_marking.py --url http://127.0.0.1:18990 --labels open-answers.json --prompt compact --container agentic-se-bench

Reports seconds per answer, exact and within-1-point agreement with the hand-labelled scores, mean absolute error and the
container's peak memory. The labelled answers live in the private assessments repo (bench/open-answers.json).
"""
import argparse
import json
import re
import subprocess
import threading
import time
import urllib.request

CURRENT_SYSTEM = ('You are a careful, fair teaching assistant for a university software engineering course. '
                  'You mark one student answer against a rubric. Go through the rubric one point at a time: for each point, '
                  'decide if the answer meets it (meaning matters, not exact words; do not reward length). '
                  'Reply with JSON only: {"checks": [{"point": "<rubric point>", "met": true|false}], '
                  '"score": <number>, "feedback": "<2-4 plain sentences to the student>"}.')
COMPACT_SYSTEM = ('You mark a student answer against a rubric. Award each rubric point only if the answer clearly meets it '
                  '(meaning, not exact words; length earns nothing). Reply with JSON: {"met": [true/false for each point in order], '
                  '"feedback": "<one sentence to the student: what is missing or what was good>"}.')


def current_prompt(item):
    return CURRENT_SYSTEM, (f'Question or task:\n{item["question"]}\n\nRubric (maximum {item["max"]:g} points):\n{item["rubric"]}\n\n'
                            f'Example of a full-mark answer:\n{item["sample"]}\n\nStudent answer:\n"""\n{item["answer"]}\n"""\n\n'
                            f'Check each rubric point, then give the score from 0 to {item["max"]:g} (steps of 0.5) as the points met, '
                            'and short feedback that names what is good and what is missing.'), 320, None


def compact_prompt(item):
    n = int(item['max'])
    schema = {'type': 'object', 'properties': {'met': {'type': 'array', 'items': {'type': 'boolean'}, 'minItems': n, 'maxItems': n},
                                                'feedback': {'type': 'string', 'maxLength': 220}}, 'required': ['met', 'feedback']}
    # question and rubric first (the same for every student, so the server reuses its cache), the answer last
    return COMPACT_SYSTEM, (f'Question: {item["question"]}\nRubric ({n} points, in order):\n{item["rubric"]}\n'
                            f'Model answer: {item["sample"]}\n\nStudent answer: {item["answer"]}'), 110, schema


EVIDENCE_SYSTEM = ('You mark a student answer against a rubric, one rubric point at a time. For each point, copy the few words of the '
                   'answer that meet it (or "" if nothing does), then decide met true or false. Meaning matters, not exact words; '
                   'length earns nothing. Then one sentence of feedback to the student.')
SHORT_SYSTEM = ('You are a careful, fair teaching assistant. Mark the student answer against the rubric, one point at a time: '
                'say in a few words why it is met or not, then met true or false. Do not reward length. Then one sentence of feedback.')


def evidence_prompt(item):
    n = int(item['max'])
    schema = {'type': 'object', 'properties': {
        'points': {'type': 'array', 'minItems': n, 'maxItems': n, 'items': {'type': 'object', 'properties': {
            'evidence': {'type': 'string', 'maxLength': 90}, 'met': {'type': 'boolean'}}, 'required': ['evidence', 'met']}},
        'feedback': {'type': 'string', 'maxLength': 220}}, 'required': ['points', 'feedback']}
    return EVIDENCE_SYSTEM, (f'Question: {item["question"]}\nRubric ({n} points, in order):\n{item["rubric"]}\n'
                             f'Model answer: {item["sample"]}\n\nStudent answer: {item["answer"]}'), 200, schema


def short_prompt(item):
    n = int(item['max'])
    schema = {'type': 'object', 'properties': {
        'checks': {'type': 'array', 'minItems': n, 'maxItems': n, 'items': {'type': 'object', 'properties': {
            'why': {'type': 'string', 'maxLength': 70}, 'met': {'type': 'boolean'}}, 'required': ['why', 'met']}},
        'feedback': {'type': 'string', 'maxLength': 220}}, 'required': ['checks', 'feedback']}
    return SHORT_SYSTEM, (f'Question: {item["question"]}\nRubric ({n} points, in order):\n{item["rubric"]}\n'
                          f'Example of a full-mark answer: {item["sample"]}\n\nStudent answer:\n"""\n{item["answer"]}\n"""'), 200, schema


def call(url, system, user, max_tokens, schema, model):
    payload = {'model': model, 'temperature': 0.0, 'max_tokens': max_tokens, 'cache_prompt': True,
               'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
    if schema:
        payload['response_format'] = {'type': 'json_schema', 'json_schema': {'name': 'mark', 'schema': schema}}
    else:
        payload['response_format'] = {'type': 'json_object'}
    req = urllib.request.Request(url.rstrip('/') + '/v1/chat/completions', data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.loads(r.read().decode())
    return out['choices'][0]['message']['content'], out.get('timings', {})


def score_of(text, kind, mx):
    m = re.search(r'\{.*\}', text, re.S)
    data = json.loads(m.group(0))
    if kind == 'compact':
        return float(sum(1 for x in data.get('met', [])[:int(mx)] if x is True))
    if kind == 'evidence':
        return float(sum(1 for x in data.get('points', [])[:int(mx)] if x.get('met') is True))
    if kind == 'short':
        return float(sum(1 for x in data.get('checks', [])[:int(mx)] if x.get('met') is True))
    s = float(data.get('score'))
    return max(0.0, min(mx, round(s * 2) / 2))


def watch_memory(container, stop, peak):
    while not stop.is_set():
        try:
            out = subprocess.run(['docker', 'stats', '--no-stream', '--format', '{{.MemUsage}}', container], capture_output=True, text=True, timeout=10).stdout
            used = out.split('/')[0].strip()
            num, unit = re.match(r'([\d.]+)\s*([A-Za-z]+)', used).groups()
            mib = float(num) * {'B': 1 / 1048576, 'KiB': 1 / 1024, 'MiB': 1, 'GiB': 1024}.get(unit, 1)
            peak[0] = max(peak[0], mib)
        except Exception:
            pass
        time.sleep(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', required=True)
    ap.add_argument('--labels', required=True)
    ap.add_argument('--prompt', choices=('current', 'compact', 'evidence', 'short'), default='compact')
    ap.add_argument('--model', default='bench')
    ap.add_argument('--container', default='')
    ap.add_argument('--label', default='')
    args = ap.parse_args()
    items = json.load(open(args.labels))
    items.sort(key=lambda i: (i['week'], i['qid']))       # grouped by question: the shared prefix stays cached
    build = {'compact': compact_prompt, 'current': current_prompt, 'evidence': evidence_prompt, 'short': short_prompt}[args.prompt]
    peak, stop = [0.0], threading.Event()
    if args.container:
        threading.Thread(target=watch_memory, args=(args.container, stop, peak), daemon=True).start()
    call(args.url, *build(items[0])[:3], build(items[0])[3], args.model)      # warm-up: load the model (not timed)
    times, exact, within1, abs_err, errors = [], 0, 0, 0.0, 0
    for it in items:
        system, user, mt, schema = build(it)
        t = time.time()
        try:
            text, _ = call(args.url, system, user, mt, schema, args.model)
            got = score_of(text, args.prompt, it['max'])
        except Exception:
            errors += 1
            got = 0.0
        times.append(time.time() - t)
        exact += got == it['expected']
        within1 += abs(got - it['expected']) <= 1
        abs_err += abs(got - it['expected'])
    stop.set()
    n = len(items)
    res = {'label': args.label, 'prompt': args.prompt, 'n': n, 'sec_per_answer': round(sum(times) / n, 2), 'p90_sec': round(sorted(times)[int(0.9 * n)], 2),
           'exact_pct': round(100 * exact / n), 'within1_pct': round(100 * within1 / n), 'mae': round(abs_err / n, 2), 'errors': errors,
           'peak_mem_mib': round(peak[0]) if args.container else None}
    print(json.dumps(res))


if __name__ == '__main__':
    main()
