"""Runs a real server and sends real parallel requests. Needs PostgreSQL."""

import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
import uvicorn

from app.db import pool
from app.main import app


@pytest.fixture(scope="session")
def base_url():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]

    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 40
    while not server.started:
        if not thread.is_alive() or time.time() > deadline:
            pytest.exit("Server did not start. Is PostgreSQL running?", 1)
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=10)


def set_stock(amount: int) -> None:
    with pool.connection() as conn:
        conn.execute("TRUNCATE orders")
        conn.execute("UPDATE products SET stock = %s WHERE id = 1", (amount,))


def read_state() -> tuple[int, int]:
    with pool.connection() as conn:
        stock = conn.execute("SELECT stock FROM products WHERE id = 1").fetchone()[0]
        orders = conn.execute("SELECT count(*) FROM orders").fetchone()[0]
    return stock, orders


def buy_in_parallel(base_url: str, requests: int) -> list[int]:
    with httpx.Client(base_url=base_url, timeout=30) as client:
        with ThreadPoolExecutor(max_workers=requests) as threads:
            jobs = [
                threads.submit(client.post, "/products/1/buy")
                for _ in range(requests)
            ]
            return [job.result().status_code for job in jobs]


def test_one_buyer_at_a_time(base_url):
    set_stock(1)
    assert httpx.post(f"{base_url}/products/1/buy").status_code == 201
    assert httpx.post(f"{base_url}/products/1/buy").status_code == 409
    assert read_state() == (0, 1)


def test_unknown_product(base_url):
    assert httpx.post(f"{base_url}/products/999/buy").status_code == 404


@pytest.mark.parametrize("stock", [1, 10])
def test_never_sells_more_than_stock(base_url, stock):
    set_stock(stock)
    codes = buy_in_parallel(base_url, requests=50)

    assert codes.count(201) == stock, f"{stock} in stock, {codes.count(201)} sold"
    assert codes.count(409) == 50 - stock
    assert read_state() == (0, stock)
