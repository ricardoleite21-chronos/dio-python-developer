"""SQLAlchemy persistence — SQLite transactional ledger and canonical ETL events."""

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy import event

metadata = sa.MetaData()
accounts = sa.Table(
    "accounts",
    metadata,
    sa.Column("id", sa.String(64), primary_key=True),
    sa.Column("label", sa.String(80), nullable=False),
    sa.Column("balance_cents", sa.BigInteger, nullable=False, default=0),
    sa.CheckConstraint("balance_cents >= 0"),
)
entries = sa.Table(
    "ledger_entries",
    metadata,
    sa.Column("key", sa.String(80), primary_key=True),
    sa.Column("account_id", sa.ForeignKey("accounts.id"), nullable=False, index=True),
    sa.Column("operation", sa.String(16), nullable=False),
    sa.Column("amount_cents", sa.BigInteger, nullable=False),
    sa.Column("balance_cents", sa.BigInteger, nullable=False),
    sa.Column("created_at", sa.String(32), nullable=False),
    sa.CheckConstraint("amount_cents > 0"),
    sa.CheckConstraint("operation IN ('deposit','withdraw')"),
    sa.CheckConstraint("balance_cents >= 0"),
)
events = sa.Table(
    "etl_events",
    metadata,
    sa.Column("event_id", sa.String(64), primary_key=True),
    sa.Column("day", sa.String(10), nullable=False, index=True),
    sa.Column("store", sa.String(40), nullable=False),
    sa.Column("kind", sa.String(12), nullable=False),
    sa.Column("channel", sa.String(20), nullable=False),
    sa.Column("amount_cents", sa.BigInteger, nullable=False),
    sa.CheckConstraint("kind IN ('sale','refund')"),
    sa.CheckConstraint("amount_cents > 0"),
)
runs = sa.Table(
    "etl_runs",
    metadata,
    sa.Column("run_id", sa.String(36), primary_key=True),
    sa.Column("created_at", sa.String(32), nullable=False),
    sa.Column("source_sha256", sa.String(64), nullable=False),
    sa.Column("read_rows", sa.Integer, nullable=False),
    sa.Column("accepted", sa.Integer, nullable=False),
    sa.Column("rejected", sa.Integer, nullable=False),
    sa.Column("duplicate", sa.Integer, nullable=False),
    sa.Column("inserted", sa.Integer, nullable=False),
    sa.Column("unchanged", sa.Integer, nullable=False),
    sa.Column("conflicts", sa.Integer, nullable=False),
)


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def engine_for(path):
    p = Path(path).expanduser().resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    engine = sa.create_engine(
        sa.URL.create("sqlite", database=str(p)), connect_args={"timeout": 10}
    )

    @event.listens_for(engine, "connect")
    def configure(dbapi_connection, _):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")
        dbapi_connection.execute("PRAGMA busy_timeout=10000")

    metadata.create_all(engine)
    return engine


@contextmanager
def write_transaction(engine):
    """Reserve SQLite writer before reading balance; commit or roll back atomically."""
    with engine.connect() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
