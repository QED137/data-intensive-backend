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
        # Check and subtract in one statement, so no request uses an old number.
        cur = conn.execute(
            "UPDATE products SET stock = stock - 1 WHERE id = %s AND stock > 0",
            (product_id,),
        )

        if cur.rowcount == 0:
            # Nothing changed: either no such product, or it is sold out.
            exists = conn.execute(
                "SELECT 1 FROM products WHERE id = %s", (product_id,)
            ).fetchone()
            if exists is None:
                raise HTTPException(404, "No such product")
            raise HTTPException(409, "Sold out")

        order = conn.execute(
            "INSERT INTO orders (product_id) VALUES (%s) RETURNING id",
            (product_id,),
        ).fetchone()

    return {"order_id": order[0]}
