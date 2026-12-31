# Incident: red build after the night merge

## What broke
| # | Symptom | Cause (file) | How found | Fix |
|---|---------|--------------|-----------|-----|
| 1 | Dashboard says "API: not running" while Docker shows the api healthy | docker-compose.yml: STORE_API_URL was http://localhost:8000 (localhost is the dashboard container itself) | git diff of the merge | set back to http://api:8000 |
| 2 | Same symptom, second half: other containers cannot connect | Dockerfile: uvicorn --host 127.0.0.1 (the in-container healthcheck still passes) | git diff of the merge | --host 0.0.0.0 |
| 3 | Security scan finds a file with API keys in the image | .dockerignore: the .env line was deleted, so COPY took it | git diff of the merge, scan report | restored .env |
| 4 | An image was built although tests failed | ci.yml: needs: test removed from build | Actions graph, git diff | restored needs: test |
| 5 | Red build / unsafe SQL guard | t2s/guard.py: ATTACH and DETACH dropped from FORBIDDEN | git diff, guard tests | restored both words |

The other seven changed files (README, comments, blank lines, a requirements.txt comment) were harmless.

## Why CI did not catch all of it
CI only runs tests and builds the image. Faults 1 and 2 are valid files that build fine: the healthcheck runs inside the api container, so 127.0.0.1 passes, and nothing in CI starts both services together. Fault 3 builds without error, since nothing scans the image contents. Fault 4 is a workflow that is valid YAML but has lost its safety link, and no test read the workflow. Fault 5 is a one-word list edit that only a guard test would notice.

## What we changed so it cannot happen again
We restored the five lines and added tests/test_day24_own.py. It runs in the normal pytest step of CI and fails if the Dockerfile does not listen on 0.0.0.0, if the dashboard URL does not use the api service name, if the dashboard does not wait for a healthy api, if .env is not in .dockerignore, if build does not need test, or if the SQL guard loses ATTACH or DETACH. A teammate's merge that breaks any of these now turns the test job red before the build starts.
