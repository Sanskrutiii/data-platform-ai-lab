import csv
import os
from pathlib import Path

import psycopg
from psycopg import sql
from dotenv import load_dotenv

from batch_tracker import calculate_file_hash

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "datapulse" / "data" / "sample"

load_dotenv(ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

TABLES = {
    "customers": ("customers.csv", "customer_id"),
    "products": ("products.csv", "product_id"),
    "orders": ("orders.csv", "order_id"),
    "order_items": ("order_items.csv", "order_item_id"),
    "payments": ("payments.csv", "payment_id"),
}


def create_batch_table():
    with psycopg.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ingestion_batches (
                    batch_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    source_name VARCHAR(100) NOT NULL,
                    file_name VARCHAR(255) NOT NULL,
                    file_hash VARCHAR(64) NOT NULL,
                    status VARCHAR(20) NOT NULL CHECK (
                        status IN ('RUNNING', 'SUCCESS', 'FAILED')
                    ),
                    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    rows_processed INTEGER DEFAULT 0,
                    error_message TEXT
                );
            """)


def is_file_unchanged(cursor, filename, file_hash):
    cursor.execute("""
        SELECT file_hash
        FROM ingestion_batches
        WHERE file_name = %s AND status = 'SUCCESS'
        ORDER BY completed_at DESC, batch_id DESC
        LIMIT 1
    """, (filename,))

    result = cursor.fetchone()
    return result is not None and result[0] == file_hash


def start_batch(filename, file_hash):
    with psycopg.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO ingestion_batches
                    (source_name, file_name, file_hash, status)
                VALUES ('NovaMart CSV', %s, %s, 'RUNNING')
                RETURNING batch_id
            """, (filename, file_hash))

            return cur.fetchone()[0]


def load_csv(cursor, table_name, filename, primary_key):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames

        if not columns or primary_key not in columns:
            raise ValueError(f"Invalid CSV structure: {filename}")

        update_columns = [c for c in columns if c != primary_key]

        updates = sql.SQL(", ").join(
            sql.SQL("{} = EXCLUDED.{}").format(
                sql.Identifier(col), sql.Identifier(col)
            )
            for col in update_columns
        )

        conditions = sql.SQL(" OR ").join(
            sql.SQL("{table}.{column} IS DISTINCT FROM EXCLUDED.{column}").format(
                table=sql.Identifier(table_name),
                column=sql.Identifier(col)
            )
            for col in update_columns
        )

        insert_sql = sql.SQL("""
            INSERT INTO {table} ({columns})
            OVERRIDING SYSTEM VALUE
            VALUES ({placeholders})
            ON CONFLICT ({pk})
            DO UPDATE SET {updates}
            WHERE {conditions}
        """).format(
            table=sql.Identifier(table_name),
            columns=sql.SQL(", ").join(map(sql.Identifier, columns)),
            placeholders=sql.SQL(", ").join(
                sql.Placeholder() for _ in columns
            ),
            pk=sql.Identifier(primary_key),
            updates=updates,
            conditions=conditions
        )

        processed = 0
        affected = 0

        for row in reader:
            values = [row[c] if row[c] != "" else None for c in columns]
            cursor.execute(insert_sql, values)
            processed += 1
            affected += cursor.rowcount

    print(
        f"{table_name}: processed={processed}, "
        f"inserted/updated={affected}, unchanged={processed - affected}"
    )

    return processed


def sync_sequence(cursor, table_name, primary_key):
    cursor.execute(
        """
        SELECT setval(
            pg_get_serial_sequence(%s, %s),
            COALESCE(MAX(id_value), 1),
            MAX(id_value) IS NOT NULL
        )
        FROM (
            SELECT {pk} AS id_value FROM {table}
        ) AS records
        """.format(
            pk=sql.Identifier(primary_key).as_string(cursor),
            table=sql.Identifier(table_name).as_string(cursor)
        ),
        (f"public.{table_name}", primary_key)
    )


def main():
    if not all(DB_CONFIG.values()):
        raise ValueError("Missing database settings in .env")

    create_batch_table()

    for table_name, (filename, primary_key) in TABLES.items():
        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        file_hash = calculate_file_hash(file_path)

        with psycopg.connect(**DB_CONFIG) as conn:
            with conn.cursor() as cur:
                unchanged = is_file_unchanged(cur, filename, file_hash)

        if unchanged:
            print(f"{filename}: SKIPPED - unchanged")
            continue

        batch_id = start_batch(filename, file_hash)

        try:
            with psycopg.connect(**DB_CONFIG) as conn:
                with conn.cursor() as cur:
                    rows = load_csv(
                        cur, table_name, filename, primary_key
                    )
                    sync_sequence(cur, table_name, primary_key)

                    cur.execute("""
                        UPDATE ingestion_batches
                        SET status = 'SUCCESS',
                            completed_at = CURRENT_TIMESTAMP,
                            rows_processed = %s
                        WHERE batch_id = %s
                    """, (rows, batch_id))

            print(f"{filename}: SUCCESS (batch {batch_id})")

        except Exception as exc:
            with psycopg.connect(**DB_CONFIG) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE ingestion_batches
                        SET status = 'FAILED',
                            completed_at = CURRENT_TIMESTAMP,
                            error_message = %s
                        WHERE batch_id = %s
                    """, (str(exc)[:4000], batch_id))

            raise

    print("\nDataPulse ingestion completed!")


if __name__ == "__main__":
    main()
