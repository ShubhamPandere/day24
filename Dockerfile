# Day 24, Challenge A: one image that runs the API (and the dashboard, see docker-compose.yml).
# Build it:  docker build -t rossmann-assistant .

FROM python:3.13-slim AS build
WORKDIR /build
COPY requirements.lock .
RUN python -m pip install --no-cache-dir -r requirements.lock
COPY . .
RUN python -m scripts.build_store && python -m scripts.build_sql_db

FROM python:3.13-slim AS runtime
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY --from=build /usr/local /usr/local
COPY --from=build /build /app
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
