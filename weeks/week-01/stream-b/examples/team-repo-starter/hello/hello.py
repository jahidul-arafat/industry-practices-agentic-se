"""Week 1 hello check for Python. Run: python3 hello/hello.py"""

import platform
import sys

MINIMUM = (3, 10)


def main() -> int:
    version = platform.python_version()
    if sys.version_info[:2] < MINIMUM:
        print(f"FAIL: Python {version} is too old. Need 3.10 or newer.")
        return 1
    print(f"Hello from Python {version} on {platform.system()}.")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
