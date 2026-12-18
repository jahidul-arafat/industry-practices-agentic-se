"""Personal API keys, encrypted at rest with a key-encryption key (AI_KEY_KEK) that exists only in the server's .env.

Never logged, never returned whole: only a masked hint (last 4 characters) is shown. Without AI_KEY_KEK nothing can be
saved (fail closed). Decryption happens only inside the gateway, for the owner's own request."""
from .. import config


class VaultUnavailable(Exception):
    pass


def _fernet():
    if not config.AI_KEY_KEK:
        raise VaultUnavailable('Personal AI keys cannot be stored on this server yet: the administrator has not set the key-encryption key.')
    from cryptography.fernet import Fernet
    try:
        return Fernet(config.AI_KEY_KEK.encode())
    except (ValueError, TypeError) as e:
        raise VaultUnavailable('The server key-encryption key is not valid.') from e


def available():
    try:
        _fernet()
        return True
    except VaultUnavailable:
        return False


def seal(secret: str, user_id: int) -> bytes:
    """Encrypt; the owner's id is bound into the plaintext so a row copied to another user does not decrypt for them."""
    secret = (secret or '').strip()
    if not secret or len(secret) > 512 or any(c.isspace() for c in secret):
        raise ValueError('That does not look like an API key.')
    return _fernet().encrypt(f'{user_id}:{secret}'.encode())


def open_(blob: bytes, user_id: int) -> str:
    from cryptography.fernet import InvalidToken
    try:
        uid, _, secret = _fernet().decrypt(bytes(blob)).decode().partition(':')
    except InvalidToken as e:
        raise VaultUnavailable('The stored key cannot be read; connect the provider again.') from e
    if uid != str(user_id):
        raise VaultUnavailable('This key belongs to another account.')
    return secret


def hint(secret: str) -> str:
    s = (secret or '').strip()
    return ('•' * 8 + s[-4:]) if len(s) >= 8 else '•' * 8


def redact(text: str, *secrets) -> str:
    """Remove any key from a text before it is shown or stored (provider error messages sometimes echo it)."""
    out = str(text or '')
    for s in secrets:
        if s and len(s) >= 6:
            out = out.replace(s, '[key removed]')
    return out[:500]
