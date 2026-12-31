# Challenge B: answers

## 1. How many times do the tests run per push, and why keep Day 11's `tests.yml`?

Twice. Both `tests.yml` (workflow `tests`) and `ci.yml` (workflow `ci`) trigger on `push` and
`pull_request`, and each has a job that runs `pytest` with the 70% coverage gate. A pull request
update triggers both workflows as well.

We keep `tests.yml` because Day 11's client tests check that file, so deleting or changing it would
break the client's UAT tests (and we never edit the client's tests to make them pass). `ci.yml` is
the full pipeline (test, then build, then the quality gate in Challenge 2); `tests.yml` stays as
the Day 11 safety net. The cost is a duplicate test run per push.

## 2. Did I change the Copilot-suggested build job?

The job was used exactly as given on the challenge page, with no edits:

```yaml
  build:
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v4
      - name: Build Docker image
        run: docker build -t rossmann-assistant:ci .
```

Nothing needed changing. `needs: test` makes the build wait for the tests, there is no secret or
push step (the image is built, not published), and it matches the style of the `test` job.
`python -m pytest tests/test_day24_ci.py` gave 4 passed and `python -m scripts.check_ci` gave
`CI check: clean`.

## 3. Experiment: remove `needs: test`, break a test, push

Status: **not run yet.** The push from this terminal failed (no GitHub credentials), so nothing has
been observed on the Actions tab. The text below is what is expected and must be confirmed on
GitHub.

Expected with `needs: test` removed and one failing test pushed:

- `ci` > `test`: red (the pytest step fails).
- `ci` > `build`: still runs, and goes green, because nothing links it to `test`. The two jobs start
  in parallel. This shows an image could be built from code whose tests fail.
- `tests` > `test` (Day 11): red as well.

With `needs: test` restored and the failing test removed, `test` runs first and `build` only starts
after it passes. If `test` fails, `build` is skipped (grey).

Fill in after running:

- Observed `test` / `build` status with `needs` removed: _TBD_
- Observed status after restoring: _TBD_
- Confirmed the failing test is no longer on the branch: _TBD_
