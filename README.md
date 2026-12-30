# Data-intensive backend labs

Small backend projects that break on purpose, so you can see a real
data bug, fix it and prove the fix with tests.

The first lab is a shop that sells more items than it has in stock.
It uses FastAPI and PostgreSQL.

## Two branches: before and after

| Branch | What it contains | Test result |
| --- | --- | --- |
| `main` | The code with the bug | 2 failed, 2 passed |
| `solution` | The fixed code | 4 passed |

The tests are the same on both branches. Only `buy()` in `app/main.py`
is different. Start on `main`, and look at `solution` only after you have
tried it yourself.

## Set up

You need Git, Python 3.10+ and Docker.

```bash
git clone https://github.com/QED137/data-intensive-backend.git
cd data-intensive-backend

docker compose up -d              # start PostgreSQL on port 5433
python3 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Step 1: see the bug

```bash
python -m pytest
```

The tests send 50 purchase requests at the same time. You should see
something like this:

```text
AssertionError: 1 in stock, 3 sold
AssertionError: 10 in stock, 50 sold
2 failed, 2 passed
```

The first number changes between runs, because it depends on how the
requests overlap. Sometimes that test even passes. That is what makes this
kind of bug hard to notice.

## Step 2: fix it yourself

1. Before changing anything, write down how two requests can both buy the
   last item.
2. Change `buy()` in `app/main.py`. Don't change the tests.
3. Run `python -m pytest` until you see `4 passed`. An unknown product must
   still return 404.
4. Undo your fix and solve it a second way. Which one do you prefer, and
   what does it cost?

## Step 3: compare with the solution

```bash
git stash                         # put your own changes aside
git switch solution
python -m pytest                  # 4 passed
git diff main solution -- app/main.py
```

To get your own version back, run `git switch main` and then `git stash pop`.

## Files

| Path | Purpose |
| --- | --- |
| `app/main.py` | The API, including `buy()` |
| `app/db.py` | The database connection pool |
| `app/schema.sql` | The `products` and `orders` tables |
| `tests/test_buy.py` | Starts the server and sends parallel requests |
| `docker-compose.yml` | The local PostgreSQL database |

## Try the API by hand

```bash
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs.

## If something goes wrong

- **`ModuleNotFoundError`:** the environment isn't active. Run
  `source .venv/bin/activate`.
- **`Server did not start`:** PostgreSQL isn't ready. Wait a few seconds and
  try again.
- **`port is already allocated`:** something else uses port 5433. Change it in
  both `docker-compose.yml` and `app/db.py`.

To stop the database, run `docker compose down`. To delete its data as well,
run `docker compose down -v`.

## Background

This lab goes with my study notes on *Designing Data-Intensive Applications*,
2nd edition, by Martin Kleppmann and Chris Riccomini. The topic is covered in
chapter 8, on transactions. The project is independent and contains no text
from the book.

Read the full guide: [Data-Intensive Backends: Theory and Practice](https://janmajay.de/blogs/data-intensive-backends.html)
