"""SQLReadonlyTool - Execute read-only SQL queries."""
import re
from typing import Any

from .base import BaseAITool


class SQLReadonlyTool(BaseAITool):
    """Tool for executing read-only SQL queries on the database."""

    name = "sql_readonly"
    description = "对系统数据库执行只读查询（仅允许 SELECT），用于数据分析和调试"
    input_schema = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "SQL 查询语句（仅允许 SELECT）",
            },
            "limit": {
                "type": "integer",
                "description": "最大返回行数",
                "default": 100,
            },
        },
    }

    # Forbidden SQL keywords
    FORBIDDEN_KEYWORDS = [
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
        "TRUNCATE", "REPLACE", "MERGE", "EXEC", "EXECUTE",
        "GRANT", "REVOKE", "COMMIT", "ROLLBACK",
    ]

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute read-only SQL query."""
        query = tool_input.get("query", "").strip()
        limit = min(tool_input.get("limit", 100), 1000)  # Max 1000 rows

        if not query:
            return self._error_result("SQL 查询不能为空")

        # Validate query
        validation = self._validate_query(query)
        if validation:
            return self._error_result(validation)

        try:
            # Add LIMIT if not present
            if "LIMIT" not in query.upper():
                query = f"{query.rstrip(';')} LIMIT {limit}"

            # Execute query
            from ....core.database import db_manager

            if not db_manager or not db_manager._connection:
                return self._error_result("数据库未连接")

            result = db_manager._connection.execute(query).fetchall()
            columns = [desc[0] for desc in db_manager._connection.description] if db_manager._connection.description else []

            # Convert to list of dicts
            rows = []
            for row in result:
                rows.append(dict(zip(columns, row)))

            return self._success_result(
                summary={
                    "rows_returned": len(rows),
                    "columns": columns,
                },
                data={
                    "columns": columns,
                    "rows": rows[:limit],
                    "total_rows": len(rows),
                },
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"SQL 执行失败: {str(e)}")

    def _validate_query(self, query: str) -> str:
        """Validate SQL query for safety. Returns error message or empty string."""
        query_upper = query.upper().strip()

        # Must start with SELECT
        if not query_upper.startswith("SELECT"):
            return "只允许 SELECT 查询"

        # Check for forbidden keywords
        for keyword in self.FORBIDDEN_KEYWORDS:
            # Use word boundary to avoid false positives
            pattern = rf'\b{keyword}\b'
            if re.search(pattern, query_upper):
                return f"禁止使用 {keyword} 语句"

        # Check for multiple statements
        if ";" in query.rstrip(";"):
            return "不允许多条 SQL 语句"

        return ""
