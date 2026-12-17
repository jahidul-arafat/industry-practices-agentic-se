"""Quiz file format v2: validation, the student view, and grading.

One engine for every question type. Standard library only, so tools/check_quiz.py
can import it without installing anything. The format is documented in docs/quiz-format.md.

A v1 file (no "format" key, every question has "options" + "answer") is valid v2:
a question without "type" is a single-choice question.
"""
import random
import re
import unicodedata

TYPES = ('single', 'multiple', 'true_false', 'matching', 'ordering', 'short_answer', 'fill_blank', 'open')
AUTO_TYPES = tuple(t for t in TYPES if t != 'open')
TYPE_LABELS = {
    'single': 'Choose one', 'multiple': 'Choose all that apply', 'true_false': 'True or false',
    'matching': 'Match each item', 'ordering': 'Put in order', 'short_answer': 'Short answer',
    'fill_blank': 'Fill in the blanks', 'open': 'Written answer (marked by your teacher)',
}
BLANK = re.compile(r'_{3,}')
FIGURE_EXT = ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp')
KINDS = ('graded', 'practice')


def qtype(q):
    return q.get('type') or 'single'


def points(q):
    p = q.get('points', 1)
    return p if isinstance(p, (int, float)) and not isinstance(p, bool) and p > 0 else 1


def normalise(text):
    """Case, accents of width, spacing and end punctuation do not matter in short answers."""
    text = unicodedata.normalize('NFKC', str(text or '')).strip().lower()
    text = re.sub(r'\s+', ' ', text)
    return text.strip(' .,;:!?"\'`')


# ---------------- validation ----------------

def validate(quiz, kind=None):
    """Return (errors, warnings) for a parsed quiz file. kind: 'graded' or 'practice' if known."""
    errors, warnings = [], []
    if not isinstance(quiz, dict):
        return ['top level must be a JSON object'], []
    fmt = quiz.get('format', 1)
    if fmt not in (1, 2):
        errors.append('"format" must be 1 or 2')
    for key in ('week', 'title', 'questions'):
        if key not in quiz:
            errors.append(f'missing "{key}"')
    if 'week' in quiz and not (isinstance(quiz['week'], int) and 1 <= quiz['week'] <= 52):
        errors.append('"week" must be a number 1-52')
    if quiz.get('kind', kind or 'graded') not in KINDS:
        errors.append('"kind" must be "graded" or "practice"')
    if kind and quiz.get('kind') and quiz['kind'] != kind:
        errors.append(f'"kind" is "{quiz["kind"]}" but the file is a {kind} file')
    if (quiz.get('kind') or kind) == 'practice' and quiz.get('set') not in (1, 2, 3):
        errors.append('a practice set needs "set": 1, 2 or 3')
    for key in ('time_limit_minutes', 'pass_mark'):
        if key in quiz and not (isinstance(quiz[key], (int, float)) and quiz[key] >= 0):
            errors.append(f'"{key}" must be a number')
    qs = quiz.get('questions')
    if not isinstance(qs, list) or not qs:
        errors.append('"questions" must be a non-empty list')
        return errors, warnings
    seen = set()
    for i, q in enumerate(qs):
        if not isinstance(q, dict):
            errors.append(f'question {i + 1}: must be an object')
            continue
        tag = q.get('id') or f'question {i + 1}'
        if not q.get('id') or not isinstance(q['id'], str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', q['id']):
            errors.append(f'{tag}: "id" must be letters, digits, - or _')
        elif q['id'] in seen:
            errors.append(f'duplicate id {q["id"]}')
        seen.add(q.get('id'))
        e, w = validate_question(q)
        errors += [f'{tag}: {x}' for x in e]
        warnings += [f'{tag}: {x}' for x in w]
    return errors, warnings


def _str_list(v, n_min=1):
    return isinstance(v, list) and len(v) >= n_min and all(isinstance(x, str) and x.strip() for x in v)


def validate_question(q):
    errors, warnings = [], []
    t = qtype(q)
    if t not in TYPES:
        return [f'unknown type "{t}" (use one of {", ".join(TYPES)})'], []
    if not isinstance(q.get('question'), str) or not q['question'].strip():
        errors.append('missing "question" text')
    if 'points' in q and points(q) != q['points']:
        errors.append('"points" must be a positive number')
    if t != 'open' and not q.get('explanation'):
        warnings.append('no "explanation" (students see it after answering)')
    if q.get('co') and not re.fullmatch(r'CO[1-7]', str(q['co'])):
        errors.append('co must be CO1-CO7')
    fig = q.get('figure')
    if fig is not None:
        if not isinstance(fig, dict) or not isinstance(fig.get('src'), str):
            errors.append('"figure" must be {"src": "...", "alt": "..."}')
        else:
            src = fig['src']
            if src.startswith(('/', '\\')) or '..' in src.replace('\\', '/').split('/') or not src.lower().endswith(FIGURE_EXT):
                errors.append('figure "src" must be a relative path to an image next to the quiz file (png, jpg, gif, svg, webp)')
            if not fig.get('alt'):
                errors.append('figure needs "alt" text (for screen readers and when the image fails)')
    if t in ('single', 'multiple'):
        opts = q.get('options')
        if not _str_list(opts, 2):
            errors.append('"options" must be a list of at least 2 texts')
            return errors, warnings
        if len(set(opts)) != len(opts):
            errors.append('duplicate options')
        if any(re.search(r'all of the above|none of the above', o, re.I) for o in opts):
            warnings.append('avoid "all/none of the above"')
        a = q.get('answer')
        if t == 'single':
            if isinstance(a, bool) or not isinstance(a, int) or not 0 <= a < len(opts):
                errors.append(f'"answer" must be an option index 0-{len(opts) - 1}')
        else:
            if not (isinstance(a, list) and a and all(isinstance(x, int) and not isinstance(x, bool) and 0 <= x < len(opts) for x in a)):
                errors.append(f'"answer" must be a list of option indexes 0-{len(opts) - 1}')
            elif len(set(a)) != len(a):
                errors.append('"answer" repeats an index')
            if 'partial_credit' in q and not isinstance(q['partial_credit'], bool):
                errors.append('"partial_credit" must be true or false')
    elif t == 'true_false':
        if not isinstance(q.get('answer'), bool):
            errors.append('"answer" must be true or false')
    elif t == 'matching':
        pairs = q.get('pairs')
        if not (isinstance(pairs, list) and len(pairs) >= 2 and all(_str_list(p, 2) and len(p) == 2 for p in pairs)):
            errors.append('"pairs" must be a list of at least 2 ["left", "right"] pairs')
        else:
            if len({p[0] for p in pairs}) != len(pairs):
                errors.append('duplicate left items')
            rights = [p[1] for p in pairs] + list(q.get('distractors') or [])
            if len(set(rights)) != len(rights):
                errors.append('duplicate right items (each right item may be used once)')
        if 'distractors' in q and not (isinstance(q['distractors'], list) and all(isinstance(x, str) for x in q['distractors'])):
            errors.append('"distractors" must be a list of texts')
    elif t == 'ordering':
        if not _str_list(q.get('items'), 3):
            errors.append('"items" must list at least 3 texts, in the correct order')
        elif len(set(q['items'])) != len(q['items']):
            errors.append('duplicate items')
    elif t == 'short_answer':
        if not _str_list(q.get('accepted')):
            errors.append('"accepted" must list at least one accepted answer')
    elif t == 'fill_blank':
        blanks = q.get('blanks')
        n = len(BLANK.findall(q.get('question', '')))
        if not (isinstance(blanks, list) and blanks and all(_str_list(b) for b in blanks)):
            errors.append('"blanks" must be a list with one list of accepted answers per blank')
        elif n != len(blanks):
            errors.append(f'the question has {n} blanks (___) but "blanks" has {len(blanks)} entries')
    elif t == 'open':
        if not q.get('rubric'):
            warnings.append('no "rubric" for the teacher who marks it')
    return errors, warnings


# ---------------- the student's view (no answers) ----------------

def _rng(seed, qid):
    return random.Random(f'{seed}:{qid}')


def public_question(q, seed=0):
    """What a student may see before answering. Never contains the answer key."""
    t = qtype(q)
    out = {'id': q['id'], 'type': t, 'question': q['question'], 'points': points(q),
           'label': TYPE_LABELS[t], 'figure': q.get('figure'), 'co': q.get('co'), 'topic': q.get('topic')}
    if t in ('single', 'multiple'):
        out['options'] = list(enumerate(q['options']))
    elif t == 'true_false':
        out['options'] = [('true', 'True'), ('false', 'False')]
    elif t == 'matching':
        rights = [p[1] for p in q['pairs']] + list(q.get('distractors') or [])
        order = list(range(len(rights)))
        _rng(seed, q['id']).shuffle(order)
        out['lefts'] = [p[0] for p in q['pairs']]
        out['rights'] = [(i, rights[i]) for i in order]
    elif t == 'ordering':
        order = list(range(len(q['items'])))
        r = _rng(seed, q['id'])
        for _ in range(5):  # avoid showing the items already in the right order
            r.shuffle(order)
            if order != sorted(order):
                break
        out['order_items'] = [(i, q['items'][i]) for i in order]
        out['positions'] = list(range(1, len(q['items']) + 1))
    elif t == 'fill_blank':
        out['parts'] = BLANK.split(q['question'])
        out['n_blanks'] = len(q['blanks'])
    return out


def public_quiz(quiz, seed=0):
    return [public_question(q, seed) for q in quiz['questions']]


# ---------------- reading answers from a form ----------------

def response_from_form(q, form):
    """form: a mapping name -> list of values (as from a multipart/urlencoded form)."""
    t, qid = qtype(q), q['id']

    def one(name):
        v = form.get(name) or []
        return v[0] if v else None

    if t == 'single':
        v = one(f'q_{qid}')
        return int(v) if v is not None and str(v).isdigit() else None
    if t == 'multiple':
        return sorted({int(v) for v in form.get(f'q_{qid}', []) if str(v).isdigit()})
    if t == 'true_false':
        v = one(f'q_{qid}')
        return {'true': True, 'false': False}.get(v)
    if t == 'matching':
        out = []
        for i in range(len(q['pairs'])):
            v = one(f'q_{qid}_{i}')
            out.append(int(v) if v is not None and str(v).isdigit() else None)
        return out
    if t == 'ordering':
        # field q_<id>_<item index> = position chosen (1..n); turn into the list of items in chosen order
        n = len(q['items'])
        pos = {}
        for i in range(n):
            v = one(f'q_{qid}_{i}')
            if v is not None and str(v).isdigit() and 1 <= int(v) <= n:
                pos[i] = int(v)
        return {str(i): p for i, p in pos.items()}
    if t == 'short_answer':
        return (one(f'q_{qid}') or '')[:500]
    if t == 'fill_blank':
        return [(one(f'q_{qid}_{i}') or '')[:200] for i in range(len(q['blanks']))]
    if t == 'open':
        return (one(f'q_{qid}') or '')[:20000]
    return None


# ---------------- grading ----------------

def grade_question(q, response):
    """Return dict(points, max, status, detail). status: correct, partial, wrong, blank, manual."""
    t, mx = qtype(q), points(q)

    def result(frac, detail=None):
        frac = max(0.0, min(1.0, frac))
        status = 'correct' if frac >= 1 else ('partial' if frac > 0 else 'wrong')
        return {'points': round(mx * frac, 2), 'max': mx, 'status': status, 'detail': detail}

    blank = response is None or response == '' or response == [] or response == {} or (
        isinstance(response, list) and all(x in (None, '') for x in response))
    if t == 'open':
        return {'points': 0, 'max': mx, 'status': 'blank' if blank or not str(response).strip() else 'manual', 'detail': None}
    if blank:
        return {'points': 0, 'max': mx, 'status': 'blank', 'detail': None}
    if t == 'single':
        return result(1.0 if response == q['answer'] else 0.0)
    if t == 'true_false':
        return result(1.0 if response is q['answer'] else 0.0)
    if t == 'multiple':
        right, chosen = set(q['answer']), set(response if isinstance(response, list) else [])
        if chosen == right:
            return result(1.0)
        if not q.get('partial_credit'):
            return result(0.0)
        n_wrong_opts = len(q['options']) - len(right)
        frac = len(chosen & right) / len(right) - (len(chosen - right) / n_wrong_opts if n_wrong_opts else 0)
        return result(frac)
    if t == 'matching':
        pairs = q['pairs']
        resp = response if isinstance(response, list) else []
        good = [i < len(resp) and resp[i] == i for i in range(len(pairs))]
        frac = sum(good) / len(pairs)
        return result(frac if q.get('partial_credit', True) else float(frac == 1), good)
    if t == 'ordering':
        n = len(q['items'])
        resp = response if isinstance(response, dict) else {}
        good = [resp.get(str(i)) == i + 1 for i in range(n)]
        frac = sum(good) / n
        return result(frac if q.get('partial_credit', False) else float(frac == 1), good)
    if t == 'short_answer':
        acc = q['accepted'] if q.get('case_sensitive') else [normalise(a) for a in q['accepted']]
        got = str(response).strip() if q.get('case_sensitive') else normalise(response)
        return result(1.0 if got in acc else 0.0)
    if t == 'fill_blank':
        resp = response if isinstance(response, list) else []
        good = [i < len(resp) and normalise(resp[i]) in [normalise(a) for a in b] for i, b in enumerate(q['blanks'])]
        frac = sum(good) / len(good)
        return result(frac if q.get('partial_credit', True) else float(frac == 1), good)
    return {'points': 0, 'max': mx, 'status': 'wrong', 'detail': None}


def grade(quiz, responses):
    """responses: {question id: response}. Returns totals plus a result per question."""
    results, auto, mx, manual = {}, 0.0, 0.0, False
    for q in quiz['questions']:
        r = grade_question(q, responses.get(q['id']))
        results[q['id']] = r
        auto += r['points']
        mx += r['max']
        manual |= r['status'] == 'manual'
    return {'points': round(auto, 2), 'max': round(mx, 2), 'needs_grading': manual, 'results': results}


def answer_text(q):
    """The correct answer in words, for explanations and teacher scripts."""
    t = qtype(q)
    if t == 'single':
        return q['options'][q['answer']]
    if t == 'multiple':
        return '; '.join(q['options'][i] for i in sorted(q['answer']))
    if t == 'true_false':
        return 'True' if q['answer'] else 'False'
    if t == 'matching':
        return '; '.join(f'{a} → {b}' for a, b in q['pairs'])
    if t == 'ordering':
        return ' → '.join(q['items'])
    if t == 'short_answer':
        return ' or '.join(q['accepted'])
    if t == 'fill_blank':
        return '; '.join(' / '.join(b) for b in q['blanks'])
    if t == 'open':
        return q.get('sample_answer') or ''
    return ''


def response_text(q, response):
    """A student's answer in words, for scripts and downloads."""
    t = qtype(q)
    if response is None or response == '' or response == [] or response == {} or (
            isinstance(response, list) and all(x in (None, '') for x in response)):
        return '(no answer)'
    try:
        if t == 'single':
            return q['options'][response]
        if t == 'multiple':
            return '; '.join(q['options'][i] for i in response) or '(no answer)'
        if t == 'true_false':
            return 'True' if response else 'False'
        if t == 'matching':
            rights = [p[1] for p in q['pairs']] + list(q.get('distractors') or [])
            return '; '.join(f'{p[0]} → {rights[response[i]] if i < len(response) and response[i] is not None and response[i] < len(rights) else "?"}'
                             for i, p in enumerate(q['pairs']))
        if t == 'ordering':
            by_pos = sorted(((p, int(i)) for i, p in response.items()))
            return ' → '.join(f'{p}. {q["items"][i]}' for p, i in by_pos)
        if t == 'fill_blank':
            return '; '.join(x or '(blank)' for x in response)
        return str(response)
    except (IndexError, KeyError, TypeError, ValueError):
        return str(response)
