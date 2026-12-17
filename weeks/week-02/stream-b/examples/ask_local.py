#!/usr/bin/env python3
"""Send a saved prompt and data files to the LOCAL model (Ollama) and print the answer.

Interview notes must only go to the local model. This script talks only to Ollama,
on your own computer, so the notes never leave it.

Works the same on macOS, Linux, Windows and inside the course Docker image.
Uses only the Python standard library (Python 3.10 or newer).

Where is Ollama?
    --host, or the OLLAMA_API_BASE environment variable, or http://127.0.0.1:11434.
    Inside the course image OLLAMA_API_BASE is already set to http://host.docker.internal:11434.

Examples:
    python3 ask_local.py prompts/01-group-notes.txt interview-quotes.csv > agent-themes.csv
    python3 ask_local.py --model qwen2.5-coder:7b prompts/01-group-notes.txt interview-quotes.csv
    python3 ask_local.py --list                     # show the models you have

The files are joined in order (prompt first, then data) and sent as one prompt.
The context window is set to --num-ctx tokens (default 8192), so longer notes are not
silently cut, as they can be with Ollama's default of 4,096.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_MODEL = "qwen2.5-coder:3b"


def base_url(arg: str | None) -> str:
    url = arg or os.environ.get("OLLAMA_API_BASE") or "http://127.0.0.1:11434"
    if not url.startswith("http"):
        url = "http://" + url
    return url.rstrip("/")


def call(url: str, path: str, payload: dict | None = None, timeout: int = 600) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ask the local Ollama model, using saved prompt and data files.")
    parser.add_argument("files", nargs="*", help="prompt file first, then data files")
    parser.add_argument("--model", default=os.environ.get("W2_MODEL", DEFAULT_MODEL),
                        help=f"Ollama model name (default {DEFAULT_MODEL}, or $W2_MODEL)")
    parser.add_argument("--host", help="Ollama address (default $OLLAMA_API_BASE or http://127.0.0.1:11434)")
    parser.add_argument("--num-ctx", type=int, default=8192, help="context window in tokens (default 8192)")
    parser.add_argument("--list", action="store_true", help="list the models Ollama has, then stop")
    args = parser.parse_args(argv)
    url = base_url(args.host)

    try:
        names = [m["name"] for m in call(url, "/api/tags", timeout=10).get("models", [])]
    except (urllib.error.URLError, OSError, ValueError) as err:
        print(f"error: cannot reach Ollama at {url} ({err}).", file=sys.stderr)
        print("Start the Ollama app, or run: ollama serve", file=sys.stderr)
        return 1

    if args.list:
        print("\n".join(names) if names else "(no models)")
        return 0
    if not args.files:
        parser.error("give a prompt file, then data files")
    if args.model not in names:
        print(f"error: model {args.model} is not in Ollama. You have: {', '.join(names) or 'none'}.",
              file=sys.stderr)
        print("Use --model with one of those names. This script never downloads a model.", file=sys.stderr)
        return 1

    parts = []
    for path in args.files:
        try:
            with open(path, encoding="utf-8-sig") as handle:
                parts.append(handle.read().rstrip("\n"))
        except OSError as err:
            print(f"error: {path}: {err}", file=sys.stderr)
            return 1
    prompt = "\n".join(parts) + "\n"

    print(f"asking {args.model} at {url} ({len(prompt.split())} words)...", file=sys.stderr)
    try:
        reply = call(url, "/api/generate", {
            "model": args.model, "prompt": prompt, "stream": False,
            "options": {"num_ctx": args.num_ctx},
        })
    except (urllib.error.URLError, OSError, ValueError) as err:
        print(f"error: the model did not answer ({err}).", file=sys.stderr)
        return 1
    sys.stdout.write(reply.get("response", "").strip() + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
