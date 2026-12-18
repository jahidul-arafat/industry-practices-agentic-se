"""Provider adapters behind one contract (providers verified against official docs on 2026-12-18). Only the gateway calls these; pages never talk to a provider.

Adapter contract:
  info()                         -> {name, host, docs, auth}
  check(key)                     -> {ok, detail, quota}             (connection test; no inference)
  models(key)                    -> [{id, name, zero (bool), price (dict), structured (bool), context}]
  zero_cost(key, model)          -> (ok, cost_status, evidence)     (fail closed: unknown price = not ok)
  generate(key, model, system, user, schema, max_tokens) -> (json_text, usage {in, out, cost})
"""
import time

from . import netguard as N

OPENROUTER = 'https://openrouter.ai/api/v1'
PRICE_FIELDS = ('prompt', 'completion', 'request', 'image', 'web_search', 'internal_reasoning', 'input_cache_read', 'input_cache_write',
                'audio', 'input_audio_cache')


class ProviderError(Exception):
    """kind: auth | quota | unavailable | timeout | blocked | bad_reply | model"""

    def __init__(self, kind, message):
        super().__init__(message)
        self.kind = kind


def _call(method, url, hosts, key=None, body=None, headers=None):
    h = dict(headers or {})
    if key:
        h['Authorization'] = f'Bearer {key}'
    try:
        return N.request(method, url, hosts, headers=h, body=body)
    except N.Blocked as e:
        raise ProviderError('blocked', str(e)) from e
    except N.HTTPError as e:
        kind = {401: 'auth', 403: 'auth', 402: 'quota', 429: 'quota', 404: 'model'}.get(e.status, 'unavailable')
        msg = ''
        if isinstance(e.body, dict):
            err = e.body.get('error')
            msg = (err.get('message') if isinstance(err, dict) else err) or e.body.get('message') or ''
            meta = ((err or {}).get('metadata') or {}) if isinstance(err, dict) else {}
            raw = str(meta.get('raw') or '')
            # 2.5.4: OpenRouter's own limit (free requests per day/minute) is 'quota'; any other 429 is the free model's
            # provider being busy (often just "Provider returned error"), which another free model may not be
            if e.status == 404 and 'data policy' in str(msg).lower():
                kind = 'policy'                  # no endpoint for this model under the requested data policy: try another
            if e.status == 429 and meta.get('error_type') != 'rate_limit_exceeded' and 'free-models-per' not in str(msg).lower():
                kind, msg = 'busy', 'The free model is busy at its provider right now (rate-limited upstream).' if 'upstream' in raw.lower() \
                    else 'The free model\'s provider returned an error (busy).'
        raise ProviderError(kind, f'{e.status} {str(msg)[:200]}'.strip()) from e
    except (TimeoutError, OSError) as e:
        raise ProviderError('timeout' if isinstance(e, TimeoutError) or 'timed out' in str(e) else 'unavailable', 'The provider did not answer.') from e


def _content(out):
    try:
        msg = out['choices'][0]['message']
        return (msg.get('content') or '').strip()
    except (KeyError, IndexError, TypeError, AttributeError) as e:
        raise ProviderError('bad_reply', 'The provider sent an unexpected reply.') from e


class OpenRouter:
    name, hosts = 'OpenRouter', ('openrouter.ai',)
    docs = 'https://openrouter.ai/docs'
    _cache = {'at': 0, 'models': None}

    def info(self):
        return {'name': self.name, 'host': self.hosts[0], 'docs': self.docs, 'auth': 'Personal API key (openrouter.ai/keys)'}

    def check(self, key):
        _, out, _ = _call('GET', f'{OPENROUTER}/key', self.hosts, key)
        d = (out.get('data') if isinstance(out, dict) else None) or {}
        d = d if isinstance(d, dict) else {}
        fm = d.get('free_model_daily_requests') if isinstance(d.get('free_model_daily_requests'), dict) else {}
        q = {'is_free_tier': d.get('is_free_tier'), 'limit': d.get('limit'), 'limit_remaining': d.get('limit_remaining'),
             'usage': d.get('usage'), 'free_daily_limit': fm.get('limit'), 'free_daily_used': fm.get('used'),
             'free_daily_remaining': fm.get('remaining')}
        return {'ok': True, 'detail': 'Key accepted by OpenRouter.', 'quota': q}

    def _all(self):
        if self._cache['models'] is None or time.time() - self._cache['at'] > 600:      # official price list, refreshed every 10 min
            _, out, _ = _call('GET', f'{OPENROUTER}/models', self.hosts)
            rows = out.get('data') if isinstance(out, dict) else None
            if not isinstance(rows, list):
                raise ProviderError('bad_reply', 'OpenRouter sent an unexpected model list.')
            self._cache.update(models=[m for m in rows if isinstance(m, dict)], at=time.time())
        return self._cache['models']

    @staticmethod
    def priced_zero(m):
        """Free only if the id is a ':free' variant AND every price item is exactly zero (verified 2026-12-18 against
        openrouter.ai/docs: '-1' means 'no fixed price' for routers and is refused; overrides must be absent or zero)."""
        if not str(m.get('id') or '').endswith(':free'):
            return False
        p = m.get('pricing')
        if not isinstance(p, dict) or 'prompt' not in p or 'completion' not in p:
            return False                                   # unknown price = not free
        items = [(k, v) for k, v in p.items() if k != 'overrides']
        ov = p.get('overrides')
        if ov not in (None, {}, []):
            items += [(f'override.{k}', v) for k, v in (ov.items() if isinstance(ov, dict) else [])] or [('overrides', 'x')]
        for k, v in items:
            try:
                if float(v) != 0.0:
                    return False
            except (TypeError, ValueError):
                return False
        return True

    def models(self, key=None):
        out = []
        for m in self._all():
            sp = m.get('supported_parameters') or []
            out.append({'id': m.get('id'), 'name': m.get('name') or m.get('id'), 'zero': self.priced_zero(m),
                        'price': m.get('pricing'), 'structured': 'structured_outputs' in sp, 'json': 'response_format' in sp,
                        'context': m.get('context_length')})
        # 2.5.3: best first: real models (not '~' aliases or routers) with structured output, then JSON mode, then the rest
        out.sort(key=lambda m: (str(m['id']).startswith('~') or '/auto' in str(m['id']) or '/free' == str(m['id'])[-5:],
                                not m['structured'], not m['json'], str(m['name']).lower()))
        return out

    def capabilities(self, model):
        m = next((x for x in self._all() if x.get('id') == model), None) or {}
        sp = m.get('supported_parameters') or []
        return {'structured': 'structured_outputs' in sp, 'json': 'response_format' in sp}

    def zero_cost(self, key, model):
        m = next((x for x in self._all() if x.get('id') == model), None)
        if m is None:
            return False, 'blocked', 'The model is not in OpenRouter\'s current model list.'
        if not self.priced_zero(m):
            return False, 'blocked', 'OpenRouter does not list this model at $0 for every price item.'
        return True, 'priced_zero', {k: m['pricing'].get(k) for k in m['pricing']}

    def generate(self, key, model, system, user, schema, max_tokens, allow_training=False):
        body = {'model': model, 'temperature': 0.2, 'max_tokens': max(max_tokens, 1200),
                'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                # 2.5.4: reasoning models spent the whole budget thinking and returned empty content
                'reasoning': {'enabled': False, 'exclude': True},
                # no 'models' fallback list (a free model can fall back to a paid one and be billed); never pay: max_price 0;
                # no provider that logs or trains on prompts. Not 'require_parameters': with a JSON schema it filtered out every
                # endpoint serving free models (404 "No endpoints found", live test 18 Dec 2026); the reply is validated here anyway.
                'provider': {'allow_fallbacks': False, 'data_collection': 'deny',
                             'max_price': {'prompt': 0, 'completion': 0, 'request': 0, 'image': 0}}}
        if allow_training and model.endswith(':free'):
            # 2.5.4 decision (docs/ai-assistant/03): many free models are served only by providers that may log or train on
            # prompts. Allowed for minimised, non-restricted context only; restricted requests keep 'deny'.
            body['provider']['data_collection'] = 'allow'
        cap = self.capabilities(model)
        if schema and (cap['json'] or cap['structured']):
            # 2.5.4: JSON mode only, never the strict schema (with free endpoints it produced "No endpoints found"); the
            # prompt carries the schema and the LMS validates every reply against it
            body['response_format'] = {'type': 'json_object'}
        _, out, _ = _call('POST', f'{OPENROUTER}/chat/completions', self.hosts, key, body)
        got = str((out or {}).get('model') or '') if isinstance(out, dict) else ''
        if got and got != model and got != model.removesuffix(':free'):
            raise ProviderError('model', f'OpenRouter answered with another model ({got}); the answer was not used.')
        if isinstance(out, dict) and (out.get('choices') or [{}])[0].get('finish_reason') == 'error':
            raise ProviderError('unavailable', 'OpenRouter reported an error during generation.')
        u = (out.get('usage') if isinstance(out, dict) else None) or {}
        text = _content(out)
        if not text:
            raise ProviderError('empty', 'The free model returned no text.')
        return text, {'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens'), 'cost': u.get('cost')}

    def generate_free(self, key, models, system, user, schema, max_tokens, on_attempt=None, allow_training=False):
        """2.5.4: the chosen model first, then at most 2 other models from the user's verified-free list, each checked against
        the current price list again (never a paid one; no OpenRouter-side fallback). Only 'busy' and 'empty' move on;
        auth, quota, a charge or a blocked destination stop at once. Returns (text, usage, model_used)."""
        tried, last = [], None
        for m in [x for i, x in enumerate(models) if x and x not in models[:i]][:3]:
            ok, _, _ = self.zero_cost(key, m)
            if not ok:
                continue
            tried.append(m)
            try:
                text, usage = self.generate(key, m, system, user, schema, max_tokens, allow_training)
                if on_attempt:
                    on_attempt(m, 'ok', usage)
                return text, usage, m
            except ProviderError as e:
                if on_attempt:
                    on_attempt(m, e.kind, {})
                last = e
                if e.kind not in ('busy', 'empty', 'policy'):
                    raise
        raise last or ProviderError('blocked', 'No verified-free model was available.')


class Custom:
    """An OpenAI-compatible endpoint an administrator approved. The administrator records why it is free (for example an
    institution-hosted model); no per-request price can be verified, so the cost status is 'approved_free'."""
    name = 'Approved endpoint'

    def __init__(self, endpoint):
        self.ep = endpoint
        self.hosts = (endpoint.host,)
        self.docs = endpoint.base_url

    def info(self):
        return {'name': self.ep.name, 'host': self.ep.host, 'docs': self.ep.base_url, 'auth': 'API key for that endpoint'}

    def check(self, key):
        self.models(key)
        return {'ok': True, 'detail': f'{self.ep.name} answered.', 'quota': None}

    def models(self, key=None):
        _, out, _ = _call('GET', self.ep.base_url.rstrip('/') + '/models', self.hosts, key)
        rows = out.get('data') if isinstance(out, dict) else out
        rows = rows if isinstance(rows, list) else []
        return [{'id': m.get('id'), 'name': m.get('id'), 'zero': True, 'price': None, 'structured': False, 'context': None}
                for m in (rows or []) if isinstance(m, dict) and m.get('id')]

    def zero_cost(self, key, model):
        if not self.ep.active or not self.ep.zero_cost_note:
            return False, 'blocked', 'This endpoint is not approved as free.'
        return True, 'approved_free', f'Approved by an administrator: {self.ep.zero_cost_note}'

    def generate(self, key, model, system, user, schema, max_tokens):
        body = {'model': model, 'temperature': 0.2, 'max_tokens': max_tokens, 'response_format': {'type': 'json_object'},
                'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
        _, out, _ = _call('POST', self.ep.base_url.rstrip('/') + '/chat/completions', self.hosts, key, body)
        u = (out.get('usage') if isinstance(out, dict) else None) or {}
        return _content(out), {'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens'), 'cost': None}


def adapter(conn, db=None):
    if conn.provider == 'openrouter':
        return OpenRouter()
    if conn.provider == 'custom' and db is not None and conn.endpoint_id:
        from ..models import AIEndpoint
        ep = db.get(AIEndpoint, conn.endpoint_id)
        if ep and ep.active:
            return Custom(ep)
    raise ProviderError('blocked', 'This provider is not available.')


CHOICES = [('openrouter', 'OpenRouter (free models only)'), ('custom', 'Endpoint approved by the university')]
# Not offered (docs/ai-assistant/02-provider-feasibility.md): GitHub Models (retired 30 July 2026), GitHub Copilot (the SDK bills
# the user's plan and exposes no $0 price), Gemini and Groq (no price API), Ollama on a laptop (unreachable from the server).
