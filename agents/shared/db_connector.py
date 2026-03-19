#!/usr/bin/env python3
"""
Zaine OS — Conector DW para agentes.
Usa variáveis DW_* do ambiente Docker.

Uso:
    python3 tools/db_connector.py "SELECT TOP 10 * FROM DimCustomer"
    python3 tools/db_connector.py --tables
    python3 tools/db_connector.py --schema DimProduct
"""

import sys
import os
import json
import argparse
import re
import time

try:
    import pymssql
except ImportError:
    print("ERROR: pymssql not installed. Run: pip3 install pymssql")
    sys.exit(1)

try:
    from tabulate import tabulate
    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False


def get_connection(timeout=30, login_timeout=10):
    server = os.environ.get("DW_SERVER", os.environ.get("DB_SERVER", ""))
    port_str = server.split(",")[-1] if "," in server else "1433"
    host = server.split(",")[0] if "," in server else server

    return pymssql.connect(
        server=host,
        port=int(port_str),
        database=os.environ.get("DW_DATABASE", os.environ.get("DB_NAME", "")),
        user=os.environ.get("DW_USER", os.environ.get("DB_USER", "")),
        password=os.environ.get("DW_PASSWORD", os.environ.get("DB_PASSWORD", "")),
        timeout=timeout,
        login_timeout=login_timeout,
    )


def run_query(sql, fmt="table"):
    try:
        conn = get_connection()
    except Exception as e:
        print(f"ERRO DE CONEXAO: {e}", file=sys.stderr)
        sys.exit(1)

    t0 = time.time()
    try:
        with conn:
            with conn.cursor(as_dict=True) as cur:
                cur.execute(sql)
                rows = cur.fetchall()
    except Exception as e:
        print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)

    elapsed = time.time() - t0

    if not rows:
        print("(sem resultados)")
        return

    if fmt == "json":
        print(json.dumps(rows, default=str, indent=2, ensure_ascii=False))
    elif fmt == "csv":
        import csv, io
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        print(out.getvalue())
    else:
        if HAS_TABULATE:
            print(tabulate(rows, headers="keys", tablefmt="rounded_outline", floatfmt=".2f"))
        else:
            headers = list(rows[0].keys())
            print(" | ".join(headers))
            print("-" * (sum(len(h) for h in headers) + 3 * len(headers)))
            for row in rows:
                print(" | ".join(str(v) for v in row.values()))

    print(f"\n{len(rows)} linha(s) retornada(s). ({elapsed:.2f}s)")


def show_tables():
    sql = """
    SELECT TABLE_NAME as tabela,
           (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS c
            WHERE c.TABLE_NAME = t.TABLE_NAME) as colunas
    FROM INFORMATION_SCHEMA.TABLES t
    WHERE TABLE_TYPE = 'BASE TABLE'
    ORDER BY TABLE_NAME
    """
    run_query(sql)


def show_schema(table):
    if not re.match(r'^\w+$', table):
        print(f"ERRO: Nome de tabela invalido: {table!r}", file=sys.stderr)
        sys.exit(1)
    sql = f"""
    SELECT COLUMN_NAME as coluna, DATA_TYPE as tipo,
           CHARACTER_MAXIMUM_LENGTH as tamanho, IS_NULLABLE as nulo
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = '{table}'
    ORDER BY ORDINAL_POSITION
    """
    run_query(sql)


def main():
    parser = argparse.ArgumentParser(description="Zaine OS — Conector DW")
    parser.add_argument("query", nargs="?", help="SQL a executar")
    parser.add_argument("--tables", action="store_true")
    parser.add_argument("--schema", "-s", metavar="TABELA")
    parser.add_argument("--fmt", choices=["table", "json", "csv"], default="table")
    args = parser.parse_args()

    if args.tables:
        show_tables()
    elif args.schema:
        show_schema(args.schema)
    elif args.query:
        run_query(args.query, fmt=args.fmt)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
