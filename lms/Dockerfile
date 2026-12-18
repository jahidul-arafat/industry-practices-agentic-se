# Course LMS image. Build from the REPO ROOT (the image carries the quiz files from weeks/):
#   docker build -f lms/Dockerfile -t jahidularafat/agentic-se-lms:dev .
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --create-home lms && mkdir -p /data/uploads /data/archives /content && chown -R lms /data
WORKDIR /srv
COPY lms/requirements.txt .
RUN pip install -r requirements.txt
COPY lms/alembic.ini lms/entrypoint.sh ./
COPY lms/migrations ./migrations
COPY lms/app ./app
# course content: the quiz files and their figures (the weeks folder is small)
COPY weeks /content/weeks
# learning materials (/materials): figures, journeys, interactive figures and the overview pages; no quiz or answer files
COPY docs/figures /content/docs/figures
COPY docs/journey /content/docs/journey
COPY docs/interactive /content/docs/interactive
COPY docs/assets /content/docs/assets
COPY docs/course-overview.md docs/agentic-toolchain.md docs/claude-code-free-models.md docs/week-layout.md /content/docs/
COPY templates /content/templates
COPY policies /content/policies
COPY docker/README.md docker/details.md /content/docker/
COPY README.md /content/README.md
ENV CONTENT_DIR=/content UPLOAD_DIR=/data/uploads PORT=8000
USER lms
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import urllib.request,os;urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",\"8000\")}/healthz',timeout=4)"
ENTRYPOINT ["./entrypoint.sh"]
CMD ["serve"]

FROM base AS test
USER root
COPY lms/requirements-dev.txt .
RUN pip install -r requirements-dev.txt
COPY lms/tests ./tests
COPY lms/deploy ./deploy
USER lms
CMD ["test"]
