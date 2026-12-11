import os
import socket

import psycopg
from flask import Flask, jsonify

app = Flask(__name__)


def db():
    with open("/run/secrets/db_password") as f:
        password = f.read().strip()
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=password,
        connect_timeout=3,
    )


@app.get("/")
def index():
    with db() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS visits (id serial PRIMARY KEY, at timestamptz DEFAULT now())")
        conn.execute("INSERT INTO visits DEFAULT VALUES")
        count = conn.execute("SELECT count(*) FROM visits").fetchone()[0]
    return jsonify(message="Hello from Docker Compose!", visits=count, served_by=socket.gethostname())


@app.get("/health")
def health():
    with db() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}
