"""Outbound HTTPS for AI providers, guarded against server-side request forgery.

- https only; the host must be on the allow list (built-in providers, or endpoints an administrator approved);
- the host is resolved here and EVERY address must be public (no private, loopback, link-local, multicast, reserved,
  CGNAT or unspecified address, IPv4 or IPv6); the connection then goes to the address that was checked (no second lookup,
  so DNS rebinding cannot swap it), with TLS verified against the host name;
- redirects are not followed automatically: each one is checked by the same rules (at most 3);
- timeouts and a response size cap."""
import http.client
import ipaddress
import json
import socket
import ssl
from urllib.parse import urljoin, urlsplit

from .. import config


class Blocked(Exception):
    """The destination is not allowed. The message is safe to show."""


class HTTPError(Exception):
    def __init__(self, status, body, headers=None):
        super().__init__(f'HTTP {status}')
        self.status, self.body, self.headers = status, body, headers or {}


CGNAT = ipaddress.ip_network('100.64.0.0/10')


def public(ip: str) -> bool:
    a = ipaddress.ip_address(ip)
    if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped:
        a = a.ipv4_mapped
    return not (a.is_private or a.is_loopback or a.is_link_local or a.is_multicast or a.is_reserved or a.is_unspecified
                or (isinstance(a, ipaddress.IPv4Address) and a in CGNAT) or getattr(a, 'is_site_local', False))


def resolve(host: str, port: int):
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as e:
        raise Blocked(f'{host} could not be resolved.') from e
    addrs = sorted({i[4][0] for i in infos})
    if not addrs:
        raise Blocked(f'{host} has no address.')
    bad = [a for a in addrs if not public(a)]
    if bad:
        raise Blocked(f'{host} resolves to a private or reserved address; AI endpoints must be public.')
    return addrs[0]


def check_url(url: str, allowed_hosts):
    p = urlsplit(url)
    try:
        port = p.port or 443
    except ValueError as e:                                  # QA05 D11: e.g. a port above 65535
        raise Blocked('The endpoint address has an invalid port.') from e
    if p.scheme != 'https':
        raise Blocked('Only https endpoints are allowed.')
    if p.username or p.password:
        raise Blocked('Endpoints may not carry credentials in the address.')
    host = (p.hostname or '').lower().rstrip('.')
    if not host:
        raise Blocked('The endpoint has no host.')
    try:
        ipaddress.ip_address(host)
        raise Blocked('Use a host name, not an IP address.')
    except ValueError:
        pass
    if host not in {h.lower().rstrip('.') for h in allowed_hosts}:
        raise Blocked(f'{host} is not an approved AI endpoint.')
    if port != 443:                                          # QA05 D10: the standard https port only
        raise Blocked('AI endpoints must use the standard https port (443).')
    return p, host, port


class _PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self, host, ip, port, timeout):
        super().__init__(host, port=port, timeout=timeout, context=ssl.create_default_context())
        self._ip = ip

    def connect(self):
        sock = socket.create_connection((self._ip, self.port), self.timeout)
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)


def request(method, url, allowed_hosts, headers=None, body=None, timeout=None, max_bytes=None, _hops=0, _deadline=None):
    """Returns (status, json_or_text, headers). Raises Blocked, HTTPError or OSError/TimeoutError."""
    import time as _time
    if not config.AI_OUTBOUND:
        raise Blocked('External AI requests are switched off on this server.')
    timeout = timeout or config.AI_PROVIDER_TIMEOUT
    _deadline = _deadline or _time.monotonic() + timeout     # QA05 D12: one deadline for the whole request, redirects included
    max_bytes = max_bytes or config.AI_MAX_RESPONSE_BYTES
    p, host, port = check_url(url, allowed_hosts)
    ip = resolve(host, port)
    conn = _PinnedHTTPS(host, ip, port, timeout)
    path = (p.path or '/') + (f'?{p.query}' if p.query else '')
    data = json.dumps(body).encode() if body is not None else None
    h = {'Accept': 'application/json', 'User-Agent': 'LMS-assistant/2.5'}
    if data is not None:
        h['Content-Type'] = 'application/json'
    h.update(headers or {})
    try:
        conn.request(method, path, body=data, headers=h)
        r = conn.getresponse()
        chunks, size = [], 0
        while True:
            left = _deadline - _time.monotonic()
            if left <= 0:
                raise TimeoutError('the provider took too long')
            conn.sock.settimeout(left)
            piece = r.read1(65536) if hasattr(r, 'read1') else r.read(65536)
            if not piece:
                break
            size += len(piece)
            if size > max_bytes:
                raise Blocked('The provider sent more data than allowed.')
            chunks.append(piece)
        raw = b''.join(chunks)
        hdrs = {k.lower(): v for k, v in r.getheaders()}
    finally:
        conn.close()
    if r.status in (301, 302, 303, 307, 308):
        if _hops >= 3 or not hdrs.get('location'):
            raise Blocked('Too many redirects.')
        nxt = urljoin(url, hdrs['location'])
        if (urlsplit(nxt).hostname or '').lower().rstrip('.') != host:   # QA05 D10: never resend the key to another host
            raise Blocked('The provider redirected to another host; not followed.')
        return request('GET' if r.status == 303 else method, nxt, allowed_hosts, headers, body, timeout, max_bytes, _hops + 1, _deadline)
    text = raw.decode('utf-8', 'replace')
    try:
        payload = json.loads(text) if text else None
    except ValueError:
        payload = text
    if r.status >= 400:
        raise HTTPError(r.status, payload, hdrs)
    return r.status, payload, hdrs
