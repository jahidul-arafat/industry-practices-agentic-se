"""The question engine: validation and grading of every question type (no database)."""
import glob
import json
import os

import pytest

from app import config, quizfmt


def Q(**kw):
    base = {'id': 'q1', 'question': 'Question?', 'explanation': 'Because.'}
    base.update(kw)
    return base


SINGLE = Q(type='single', options=['a', 'b', 'c', 'd'], answer=2)
MULTI = Q(type='multiple', options=['a', 'b', 'c', 'd'], answer=[0, 2], partial_credit=True)
TF = Q(type='true_false', answer=False)
MATCH = Q(type='matching', pairs=[['A', '1'], ['B', '2'], ['C', '3']], distractors=['4'])
ORDER = Q(type='ordering', items=['x', 'y', 'z'])
SHORT = Q(type='short_answer', accepted=['Git Diff', 'diff'])
FILL = Q(type='fill_blank', question='First ___ then ___.', blanks=[['add', 'stage'], ['commit']])
OPEN = Q(type='open', rubric='r', points=3)


def g(q, r):
    return quizfmt.grade_question(q, r)


def test_single():
    assert g(SINGLE, 2)['status'] == 'correct'
    assert g(SINGLE, 1)['points'] == 0
    assert g(SINGLE, None)['status'] == 'blank'


def test_v1_question_without_type_is_single():
    v1 = {'id': 'q1', 'question': 'Q', 'options': ['a', 'b', 'c', 'd'], 'answer': 0, 'explanation': 'e'}
    assert quizfmt.validate_question(v1) == ([], [])
    assert g(v1, 0)['status'] == 'correct'


def test_multiple_partial_and_strict():
    assert g(MULTI, [0, 2])['points'] == 1
    assert g(MULTI, [0])['points'] == 0.5
    assert g(MULTI, [0, 1])['points'] == 0          # one right, one wrong cancel out
    assert g(MULTI, [0, 1, 2, 3])['points'] == 0    # ticking everything earns nothing
    strict = dict(MULTI, partial_credit=False)
    assert g(strict, [0])['points'] == 0
    assert g(strict, [2, 0])['points'] == 1


def test_true_false():
    assert g(TF, False)['status'] == 'correct'
    assert g(TF, True)['status'] == 'wrong'
    assert g(TF, None)['status'] == 'blank'


def test_matching():
    assert g(MATCH, [0, 1, 2])['points'] == 1
    r = g(MATCH, [0, 2, 1])
    assert r['status'] == 'partial' and round(r['points'], 2) == 0.33
    assert g(MATCH, [3, 3, 3])['points'] == 0
    assert g(dict(MATCH, partial_credit=False), [0, 1, 1])['points'] == 0


def test_ordering():
    right = {'0': 1, '1': 2, '2': 3}
    assert g(ORDER, right)['points'] == 1
    assert g(ORDER, {'0': 2, '1': 1, '2': 3})['points'] == 0          # all-or-nothing by default
    assert g(dict(ORDER, partial_credit=True), {'0': 2, '1': 1, '2': 3})['points'] == pytest.approx(0.33, abs=0.01)
    assert g(ORDER, {})['status'] == 'blank'


def test_short_answer_normalises_case_and_space():
    assert g(SHORT, '  git   DIFF. ')['status'] == 'correct'
    assert g(SHORT, 'diff')['status'] == 'correct'
    assert g(SHORT, 'git log')['status'] == 'wrong'
    assert g(dict(SHORT, case_sensitive=True), 'git diff')['status'] == 'wrong'
    assert g(dict(SHORT, case_sensitive=True), 'Git Diff')['status'] == 'correct'


def test_fill_blank():
    assert g(FILL, ['Stage', 'COMMIT'])['points'] == 1
    assert g(FILL, ['add', 'push'])['points'] == 0.5
    assert g(FILL, ['', ''])['status'] == 'blank'


def test_open_needs_teacher():
    assert g(OPEN, 'my answer') == {'points': 0, 'max': 3, 'status': 'manual', 'detail': None}
    assert g(OPEN, '   ')['status'] == 'blank'


def test_points_weighting_and_totals():
    quiz = {'week': 1, 'title': 't', 'questions': [SINGLE, dict(MULTI, id='q2', points=2), dict(OPEN, id='q3')]}
    res = quizfmt.grade(quiz, {'q1': 2, 'q2': [0], 'q3': 'text'})
    assert res['points'] == 2 and res['max'] == 6 and res['needs_grading']


def test_public_view_never_contains_the_key():
    for q in (SINGLE, MULTI, TF, MATCH, ORDER, SHORT, FILL, OPEN):
        p = quizfmt.public_question(dict(q, sample_answer='SECRET-SAMPLE', rubric='SECRET-RUBRIC'), seed=7)
        text = json.dumps(p)
        for k in ('answer', 'accepted', 'blanks', 'explanation', 'pairs', 'rubric', 'sample_answer'):
            assert k not in p
        assert 'SECRET' not in text and 'Because.' not in text and 'Git Diff' not in text


def test_form_parsing_round_trip():
    form = {'q_q1': ['2']}
    assert quizfmt.response_from_form(SINGLE, form) == 2
    assert quizfmt.response_from_form(MULTI, {'q_q1': ['2', '0', 'x']}) == [0, 2]
    assert quizfmt.response_from_form(TF, {'q_q1': ['false']}) is False
    assert quizfmt.response_from_form(MATCH, {'q_q1_0': ['0'], 'q_q1_1': ['1'], 'q_q1_2': ['']}) == [0, 1, None]
    assert quizfmt.response_from_form(ORDER, {'q_q1_0': ['1'], 'q_q1_1': ['2'], 'q_q1_2': ['9']}) == {'0': 1, '1': 2}
    assert quizfmt.response_from_form(FILL, {'q_q1_0': ['add']}) == ['add', '']


@pytest.mark.parametrize('bad, msg', [
    (Q(type='single', options=['a', 'b'], answer=5), 'answer'),
    (Q(type='multiple', options=['a', 'b'], answer=1), 'answer'),
    (Q(type='true_false', answer='yes'), 'true or false'),
    (Q(type='matching', pairs=[['a', '1']]), 'pairs'),
    (Q(type='ordering', items=['a', 'b']), 'items'),
    (Q(type='short_answer', accepted=[]), 'accepted'),
    (Q(type='fill_blank', question='one ___ blank', blanks=[['a'], ['b']]), 'blanks'),
    (Q(type='essay'), 'unknown type'),
    (Q(type='single', options=['a', 'b'], answer=0, figure={'src': '../secret.png', 'alt': 'x'}), 'figure'),
    (Q(type='single', options=['a', 'b'], answer=0, figure={'src': 'f.png'}), 'alt'),
])
def test_validator_catches_mistakes(bad, msg):
    errors, _ = quizfmt.validate_question(bad)
    assert any(msg in e for e in errors), errors


def test_practice_needs_a_set_number():
    quiz = {'format': 2, 'kind': 'practice', 'week': 1, 'title': 't', 'questions': [SINGLE]}
    assert any('set' in e for e in quizfmt.validate(quiz)[0])


REAL_CONTENT = os.environ.get('REAL_CONTENT_DIR', '/content')   # the course files baked into the image


def test_every_practice_set_in_the_course_is_valid():
    files = glob.glob(os.path.join(REAL_CONTENT, 'weeks', '*', 'practice', 'set-*.json'))
    assert len(files) >= 2
    for f in files:
        errors, _ = quizfmt.validate(json.load(open(f, encoding='utf-8')), 'practice')
        assert not errors, (f, errors)


def test_no_graded_quiz_in_the_public_course_files():
    assert not glob.glob(os.path.join(REAL_CONTENT, '**', 'quiz.json'), recursive=True)


def test_sample_sets_cover_every_type():
    types = set()
    for f in glob.glob(os.path.join(config.CONTENT_DIR, 'weeks', '*', 'practice', 'set-*.json')):
        quiz = json.load(open(f, encoding='utf-8'))
        types |= {quizfmt.qtype(q) for q in quiz['questions']}
        assert any(q.get('figure') for q in quiz['questions'])
    assert types == set(quizfmt.TYPES)
