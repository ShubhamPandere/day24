# Challenge A: Check question answers

1. **One mistake the file checker would not catch:** Setting `STORE_API_URL` to
   `http://localhost:8000` would pass the check that the variable exists, but
   fail at runtime because `localhost` inside the dashboard container refers to
   that container, not the API. Use `http://api:8000`.

2. **How the dashboard runs Streamlit:** The `dashboard` service's `command`
   runs `python -m streamlit run app/dashboard.py`. This overrides the image's
   default command, which starts the API.

3. **Why set `STORE_API_URL` in Compose:** The `.env` value is useful when
   running the dashboard directly on the laptop, but its `localhost` address
   points to the dashboard container when it runs in Docker. Compose sets
   `STORE_API_URL` to `http://api:8000`, using the API service name; the
   Compose `environment` value takes precedence over the same variable from
   `env_file`.
