"""Local language model (llama.cpp server in the LMS's own container; never the production Ollama).

Everything here is advisory: a teacher sees every AI score and can change it. Prompts ask for JSON
so answers can be checked; anything malformed is reported, not guessed.
"""
import json
import math
import re
import urllib.error
import urllib.request

from . import config


class AIUnavailable(Exception):
    pass


def _post(url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        raise AIUnavailable(f'the local model did not answer ({e})') from e


def marker_alias():
    """The marker model's name (admin setting, AI page); the server loads the file named in the same setting."""
    from . import policy
    try:
        return (policy.get('llm_model') or {}).get('alias') or config.LLM_MODEL
    except Exception:
        return config.LLM_MODEL


def chat(system, user, max_tokens=400, json_mode=False, temperature=0.2, schema=None):
    """Returns (text, model). Raises AIUnavailable. schema: a JSON schema the server enforces with a grammar (no retries needed)."""
    if not config.LLM_URL:
        raise AIUnavailable('the local model is not configured on this server')
    model = marker_alias()
    payload = {'model': model, 'temperature': temperature, 'max_tokens': max_tokens, 'cache_prompt': True,
               'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
    if schema:
        payload['response_format'] = {'type': 'json_schema', 'json_schema': {'name': 'reply', 'schema': schema}}
    elif json_mode:
        payload['response_format'] = {'type': 'json_object'}
    out = _post(config.LLM_URL.rstrip('/') + '/v1/chat/completions', payload, config.AI_TIMEOUT)
    try:
        text = out['choices'][0]['message']['content'].strip()
    except (KeyError, IndexError, TypeError) as e:
        raise AIUnavailable('the local model sent an unexpected reply') from e
    return text, f'{out.get("model") or model} (llama.cpp)'


def embed(texts):
    """List of vectors for a list of texts. Raises AIUnavailable."""
    if not config.EMBED_URL:
        raise AIUnavailable('the embedding model is not configured on this server')
    out = _post(config.EMBED_URL.rstrip('/') + '/v1/embeddings', {'model': config.EMBED_MODEL, 'input': texts}, config.AI_TIMEOUT)
    try:
        return [d['embedding'] for d in sorted(out['data'], key=lambda d: d['index'])], config.EMBED_MODEL
    except (KeyError, TypeError) as e:
        raise AIUnavailable('the embedding model sent an unexpected reply') from e


def cosine(a, b):
    num = sum(x * y for x, y in zip(a, b))
    den = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return num / den if den else 0.0


def parse_json(text):
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise ValueError('no JSON object in the reply')
    return json.loads(m.group(0))


# Benchmarked on 32 labelled answers (lms/details.md, "Marking speed and quality"): this rubric-check prompt with
# Qwen2.5-1.5B marks best (mean error 0.36 points); shorter prompts and smaller models were faster but far less accurate.
SYSTEM_ASSESS = ('You are a careful, fair teaching assistant for a university software engineering course. '
                 'You mark one student answer against a rubric. Go through the rubric one point at a time: for each point, '
                 'decide if the answer meets it (meaning matters, not exact words; do not reward length). '
                 'Reply with JSON only: {"checks": [{"point": "<rubric point>", "met": true|false}], '
                 '"score": <number>, "feedback": "<2-4 plain sentences to the student>"}.')


# The compact profile (benchmarked with Qwen3-1.7B: 10.6 s per answer, mean error 0.56 points): yes/no per rubric point under a
# JSON schema, question and rubric first so the server reuses its cache across students, the answer last.
SYSTEM_COMPACT = ('You mark a student answer against a rubric. Award each rubric point only if the answer clearly meets it '
                  '(meaning, not exact words; length earns nothing). Reply with JSON: {"met": [true/false for each point in order], '
                  '"feedback": "<one sentence to the student: what is missing or what was good>"}.')
PROMPTS = ('rubric', 'compact')


def marker_prompt():
    """The marking prompt that goes with the marker model (admin setting on Admin > AI)."""
    from . import policy
    try:
        m = policy.get('llm_model') or {}
    except Exception:
        m = {}
    p = m.get('prompt')
    if p in PROMPTS:
        return p
    return 'compact' if 'qwen3' in (m.get('alias') or m.get('file') or '').lower() else 'rubric'


def _rubric_points(rubric, n):
    lines = [re.sub(r'^\s*(?:[-*•]|\d+[.)])\s*', '', x).strip() for x in (rubric or '').splitlines() if x.strip()]
    return lines if len(lines) == n else [f'rubric point {i + 1}' for i in range(n)]


def assess_compact(question, rubric, sample, answer, max_points):
    n = max(1, min(10, int(float(max_points) + 0.5)))
    schema = {'type': 'object', 'properties': {'met': {'type': 'array', 'items': {'type': 'boolean'}, 'minItems': n, 'maxItems': n},
                                                'feedback': {'type': 'string', 'maxLength': 220}}, 'required': ['met', 'feedback']}
    prompt = (f'Question: {question.strip()[:3000]}\nRubric ({n} points, in order):\n'
              f'{(rubric or "Judge correctness, clarity and reasoning.").strip()[:2000]}\n'
              + (f'Model answer: {sample.strip()[:1500]}\n' if sample else '')
              + f'\nStudent answer: {(answer or "").strip()[:6000]}')
    text, model = chat(SYSTEM_COMPACT, prompt, max_tokens=110 + 6 * max(0, n - 3), temperature=0.0, schema=schema)
    data = parse_json(text)
    met = [x is True for x in (data.get('met') or [])][:n]
    met += [False] * (n - len(met))
    score = max(0.0, min(float(max_points), int(float(max_points) * sum(met) / n * 2 + 0.5) / 2))
    return {'score': score, 'feedback': str(data.get('feedback', '')).strip()[:2000], 'model': model,
            'checks': [{'point': p[:200], 'met': m} for p, m in zip(_rubric_points(rubric, n), met)]}


def assess(question, rubric, sample, answer, max_points):
    """Rubric-based marking. Returns dict(score, feedback, model, checks). The prompt follows the marker model setting."""
    if marker_prompt() == 'compact':
        return assess_compact(question, rubric, sample, answer, max_points)
    prompt = (f'Question or task:\n{question.strip()[:3000]}\n\nRubric (maximum {max_points:g} points):\n{(rubric or "Judge correctness, clarity and reasoning.").strip()[:2000]}\n\n'
              + (f'Example of a full-mark answer:\n{sample.strip()[:1500]}\n\n' if sample else '')
              + f'Student answer:\n"""\n{(answer or "").strip()[:6000]}\n"""\n\n'
              f'Check each rubric point, then give the score from 0 to {max_points:g} (steps of 0.5) as the points met, '
              'and short feedback that names what is good and what is missing.')
    text, model = chat(SYSTEM_ASSESS, prompt, max_tokens=320, json_mode=True, temperature=0.1)
    data = parse_json(text)
    score = float(data.get('score'))
    if math.isnan(score):
        raise ValueError('score is not a number')
    score = max(0.0, min(float(max_points), round(score * 2) / 2))
    checks = [c for c in (data.get('checks') or []) if isinstance(c, dict)][:10]
    return {'score': score, 'feedback': str(data.get('feedback', '')).strip()[:2000], 'model': model,
            'checks': [{'point': str(c.get('point', ''))[:200], 'met': bool(c.get('met'))} for c in checks]}


def explain_mistake(question, student_answer, right_answer, explanation):
    system = ('You help a university student understand a mistake in a practice quiz. Talk to the student as "you". Be kind and brief (3-5 sentences). '
              'Say why their answer is not right, why the correct one is, and one tip to remember. Plain English.')
    prompt = (f'Question: {question}\nStudent answered: {student_answer}\nCorrect answer: {right_answer}\n'
              f'Teacher explanation: {explanation or "(none)"}')
    return chat(system, prompt, max_tokens=300, temperature=0.3)


def draft_feedback(task, answer, grade=None, max_points=None):
    system = ('You draft feedback a teacher will edit before sending. Address the student directly, 3-5 sentences: '
              'one strength, the most important improvement, and one concrete next step. Plain English, no grades.')
    prompt = f'Task:\n{task[:3000]}\n\nStudent work:\n"""\n{(answer or "")[:6000]}\n"""' + (
        f'\n\nThe teacher\'s mark: {grade:g} / {max_points:g}' if grade is not None else '')
    return chat(system, prompt, max_tokens=300, temperature=0.4)


def reflection_feedback(prompts_and_answers):
    """2.6.1: a draft of feedback on a reflection, for the teacher to edit. Formative: strengths, one improvement, a question
    that deepens the reflection. Never writes the reflection for the student; never a mark."""
    system = ('You draft formative feedback a teacher will edit before releasing it. Address the student directly in 3-5 sentences: '
              'one specific strength, the most useful improvement (for example a concrete example, a link between theory and practice, '
              'or a plan for next week), and one question that deepens the reflection. Do not rewrite the reflection, do not give a mark, '
              'do not judge the person, only the writing.')
    return chat(system, prompts_and_answers[:6000], max_tokens=300, temperature=0.4)


SYSTEM_QUESTIONS = (
    'You write practice quiz questions for a university course in JSON. Use only facts from the material given. '
    'Reply with JSON only: {"questions": [ ... ]}. Each question has "id" (p01, p02, ...), "type", "question", "explanation" '
    'and the fields of its type: single: "options" (4 texts), "answer" (index 0-3); multiple: "options", "answer" (list of indexes); '
    'true_false: "answer" (true/false); short_answer: "accepted" (list of texts); '
    'fill_blank: question text with ___ per blank, "blanks" (list of lists of accepted texts); '
    'ordering: "items" (3-5 texts in the correct order); matching: "pairs" (list of [left, right]). '
    'For "answer", count options from 0: the first option is 0. Do not put letters like "A)" in options. '
    'Plain English, sentences under 30 words, believable wrong options, no "all of the above".')


def question_drafts(material, week, n, types):
    prompt = (f'Week {week} course material:\n"""\n{material[:7000]}\n"""\n\nWrite {n} practice questions. '
              f'Use these types, mixed: {", ".join(types)}.')
    text, model = chat(SYSTEM_QUESTIONS, prompt, max_tokens=1800, json_mode=True, temperature=0.5)
    return parse_json(text), model


def summarise(system, facts, max_tokens=350):
    return chat(system, facts, max_tokens=max_tokens, temperature=0.3)


def student_feedback(items):
    """items: [{id, question, yours, right, marks}] for one student's wrong or partly wrong answers.
    Returns ({id: feedback}, summary, model)."""
    system = ('You write short, specific feedback for a university student on their quiz. For each listed question write ONE sentence '
              '(at most 25 words): what was wrong, the right idea, and what to review. Then a 2-sentence overall summary, encouraging and concrete. '
              'Talk to the student as "you". Reply with JSON only: {"feedback": {"<id>": "<text>", ...}, "summary": "<text>"}.')
    lines = '\n\n'.join(f'[{i["id"]}] Question: {i["question"][:600]}\nStudent answered: {i["yours"][:600]}\n'
                        + (f'Correct answer: {i["right"][:400]}\n' if i.get('right') else '') + f'Marks: {i["marks"]}' for i in items)
    text, model = chat(system, lines or 'All answers were correct.', max_tokens=160 + 80 * len(items), json_mode=True, temperature=0.3)
    data = parse_json(text)
    fb = data.get('feedback') if isinstance(data.get('feedback'), dict) else {}
    return {str(k): str(v).strip()[:1000] for k, v in fb.items()}, str(data.get('summary', '')).strip()[:1500], model


def wrong_feedback(question, response, right, explanation):
    """One sentence for a wrong answer to an auto-marked question. The batch asks once per distinct wrong answer and reuses it."""
    system = ('You help a university student see why a quiz answer is wrong. Reply with JSON {"feedback": "<ONE sentence, at most 30 words, '
              'to the student as you: why the answer is wrong and the right idea>"}.')
    user = (f'Question: {question[:700]}\nCorrect answer: {right[:300]}\n' + (f'Teacher note: {explanation[:300]}\n' if explanation else '')
            + f'Student answered: {response[:300]}')
    schema = {'type': 'object', 'properties': {'feedback': {'type': 'string', 'maxLength': 240}}, 'required': ['feedback']}
    text, model = chat(system, user, max_tokens=80, schema=schema, temperature=0.2)
    return str(parse_json(text).get('feedback', '')).strip()[:400], model
