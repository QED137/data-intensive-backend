# Order lab

A small FastAPI and PostgreSQL service with a deliberate bug.
You need Python 3.10+ and Docker.

## Overselling (Lab 2 in the blog)

The fix is on the `solution` branch. Try it yourself first.

1. Start the database: `docker compose up -d`
2. Create an environment: `python -m venv .venv`
3. Activate it: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
4. Install packages: `pip install -r requirements.txt`
5. Run the tests: `python -m pytest`

`test_never_sells_more_than_stock` should fail. The other tests should pass.

### Your task

1. Before changing anything, write down how two requests can both succeed.
2. Fix `buy()` in `app/main.py`. Don't edit the tests.
3. Make every test pass. An unknown product must still return 404.
4. Undo your fix and solve it a second way.
5. Write down which way you prefer and what it costs.

To try the API by hand, run `uvicorn app.main:app --reload` and open
http://127.0.0.1:8000/docs.

To start again with an empty database: `docker compose down -v`
