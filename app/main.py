from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.db import create_tables, pool


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open(wait=True)
    create_tables()
    yield
    pool.close()


app = FastAPI(lifespan=lifespan)


# Plain "def", not "async def": psycopg's normal connection blocks, so FastAPI
# runs this function in a thread pool and requests really do overlap.
@app.post("/products/{product_id}/buy", status_code=201)
def buy(product_id: int):
    # One transaction: commits when the block ends, rolls back on an exception.
    with pool.connection() as conn:
        # TODO (Lab 1): this code sells the last item more than once. Why?
        row = conn.execute(
            "SELECT stock FROM products WHERE id = %s", (product_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(404, "No such product")

        stock = row[0]
        if stock <= 0:
            raise HTTPException(409, "Sold out")

        conn.execute(
            "UPDATE products SET stock = %s WHERE id = %s",
            (stock - 1, product_id),
        )
        order = conn.execute(
            "INSERT INTO orders (product_id) VALUES (%s) RETURNING id",
            (product_id,),
        ).fetchone()

    return {"order_id": order[0]}
