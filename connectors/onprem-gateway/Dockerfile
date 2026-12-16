FROM python:3.12-slim

RUN useradd --create-home --shell /usr/sbin/nologin appuser
WORKDIR /app

COPY rhinotenders-connect-agent.py /app/rhinotenders-connect-agent.py
RUN mkdir -p /data/state /data/outbox && chown -R appuser:appuser /app /data

USER appuser
ENV RHINO_STATE_FILE=/data/state/cursor.json
ENV RHINO_OUTPUT_DIR=/data/outbox

CMD ["python3", "/app/rhinotenders-connect-agent.py"]
