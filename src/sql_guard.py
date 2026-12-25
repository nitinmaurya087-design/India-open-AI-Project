"""Strict read-only SQL validator for AI Ask Data."""

from __future__ import annotations

import re

ALLOWED_TABLES = {
    "cleaned_orders",
    "cleaned_refunds",
    "data_quality_audit",
    "customers",
    "stores",
    "riders",
    "experiment_assignment",
    "cost_rider_by_hour",
    "v_order_economics",
}

FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "ATTACH",
    "DETACH",
    "COPY",
    "INSTALL",
    "LOAD",
    "PRAGMA",
    "CALL",
    "EXPORT",
    "IMPORT",
    "SET",
    "RESET",
    "TRUNCATE",
    "REPLACE",
    "MERGE",
    "GRANT",
    "REVOKE",
    "VACUUM",
}

FORBIDDEN_FUNCTIONS = (
    "read_csv",
    "read_parquet",
    "read_json",
    "read_text",
    "read_blob",
    "glob",
    "httpfs",
    "getenv",
)


def validate_readonly_sql(sql: str) -> tuple[bool, str]:
    """Validate that SQL is a single, safe SELECT/WITH query over approved tables."""
    if not sql or not sql.strip():
        return False, "Query cannot be empty."

    cleaned = sql.strip()
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()

    if ";" in cleaned:
        return False, "Multiple SQL statements are not permitted."

    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        return False, "SQL comments are not permitted."

    upper = cleaned.upper()
    if not (upper.startswith("SELECT") or upper.startswith("WITH")):
        return False, "Only SELECT (or WITH ... SELECT) queries are permitted."

    tokens = set(re.findall(r"\b[A-Z_]+\b", upper))
    blocked = tokens.intersection(FORBIDDEN_KEYWORDS)
    if blocked:
        return False, f"Forbidden SQL keyword(s): {', '.join(sorted(blocked))}"

    lower = cleaned.lower()
    for fn in FORBIDDEN_FUNCTIONS:
        if fn in lower:
            return False, f"External file/system function '{fn}' is not permitted."

    if ".." in cleaned or "/" in cleaned or "\\" in cleaned:
        # Allow division '/' only when not part of a path? Safer: block file-like paths or check quotes
        if re.search(r"['\"][^'\"]*[/\\][^'\"]*['\"]", cleaned):
            return False, "File paths inside SQL literals are not permitted."

    # Check referenced FROM / JOIN tables against allowlist
    referenced = re.findall(r"\b(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)", cleaned, flags=re.IGNORECASE)
    cte_names = set(re.findall(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s+AS\s*\(", cleaned, flags=re.IGNORECASE))
    for tbl in referenced:
        if tbl.lower() not in ALLOWED_TABLES and tbl not in cte_names:
            return False, f"Table or view '{tbl}' is not in the approved allowlist."

    return True, "OK"
