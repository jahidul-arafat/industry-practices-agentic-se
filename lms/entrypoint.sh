#!/bin/sh
# serve: migrate the database, import quiz content, start the web server.  test: run the test suite.
set -e
case "${1:-serve}" in
  serve)
    alembic upgrade head
    python -m app.cli sync || echo "content sync reported problems (see above); continuing"
    exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --proxy-headers --forwarded-allow-ips '*' --workers 1 --no-server-header
    ;;
  worker)
    exec python -m app.worker
    ;;
  test)
    exec python -m pytest -q -p no:cacheprovider tests
    ;;
  *)
    exec "$@"
    ;;
esac
