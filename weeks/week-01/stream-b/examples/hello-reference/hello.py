"""Week 1 hello check for Python. Run: python3 hello/hello.py"""

import platform
import sys

MINIMUM = (3, 10)


def is_supported(version: tuple) -> bool:
    """True if a (major, minor) Python version meets the course minimum."""
    return tuple(version[:2]) >= MINIMUM


def main() -> int:
    version = platform.python_version()
    if not is_supported(sys.version_info[:2]):
        print(f"FAIL: Python {version} is too old. Need 3.10 or newer.")
        return 1
    print(f"Hello from Python {version} on {platform.system()}.")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
