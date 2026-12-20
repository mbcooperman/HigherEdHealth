"""Checks SCHEMA.md and the read-only Claude connection in .mcp.json."""
import asyncio
import hashlib
import json
import sqlite3
import unittest

import build_mcp_metadata as meta
from build_database import DASHBOARD_DB, DASHBOARD_TABLES, PROJECT

try:
    import mcp_sqlite  # noqa: F401  (the server itself)
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    ClientSession = None


def ask(*calls):
    """Starts the server exactly as .mcp.json does and returns [(is_error, text), ...]."""
    config = json.loads((PROJECT / ".mcp.json").read_text())["mcpServers"]["highered-health"]

    async def run():
        server = StdioServerParameters(command=config["command"], args=config["args"], cwd=PROJECT)
        async with stdio_client(server) as streams, ClientSession(*streams) as session:
            await session.initialize()
            results = [await session.call_tool(name, arguments) for name, arguments in calls]
            return [(r.isError, r.content[0].text) for r in results]
    return asyncio.run(run())


def sql(text):
    return "sqlite_execute", {"sql": text}


class SchemaGuide(unittest.TestCase):
    def test_metadata_is_up_to_date(self):
        self.assertEqual(json.loads(meta.METADATA.read_text()), meta.build_metadata(),
                         "run python build_mcp_metadata.py")

    @unittest.skipUnless(DASHBOARD_DB.exists(), "dashboard.db has not been built")
    def test_every_table_column_and_flag_is_described(self):
        db = sqlite3.connect(f"{DASHBOARD_DB.as_uri()}?mode=ro", uri=True)
        self.addCleanup(db.close)
        tables = meta.build_metadata()["databases"]["dashboard"]["tables"]
        self.assertEqual(set(tables), set(DASHBOARD_TABLES))
        for table in DASHBOARD_TABLES:
            with self.subTest(table):
                columns = [row[1] for row in db.execute(f"PRAGMA table_info({table})")]
                self.assertEqual(list(tables[table]["columns"]), columns)
        for flag, in db.execute("SELECT DISTINCT flag FROM flags"):
            self.assertIn(f"{flag} (", tables["flags"]["columns"]["flag"])


@unittest.skipUnless(ClientSession and DASHBOARD_DB.exists(), "needs mcp-sqlite and dashboard.db")
class Connection(unittest.TestCase):
    def test_reads_work_and_the_catalog_has_descriptions(self):
        catalog, count = ask(("sqlite_get_catalog", {}), sql("SELECT COUNT(*) FROM scores"))
        self.assertIn("NULL means unknown", catalog[1])
        self.assertIn("STRUCTURAL_DEFICIT (Warning)", catalog[1])
        self.assertEqual(count[0], False)

    def test_every_write_is_refused(self):
        before = hashlib.sha256(DASHBOARD_DB.read_bytes()).hexdigest()
        writes = ["DELETE FROM scores", "UPDATE scores SET composite_score = 100",
                  "INSERT INTO flags VALUES (1, 2024, 'X', 'Y')", "DROP TABLE flags",
                  "CREATE TABLE extra (a INTEGER)", "PRAGMA user_version = 5"]
        for statement, (is_error, text) in zip(writes, ask(*map(sql, writes))):
            with self.subTest(statement):
                self.assertTrue(is_error, text)
                self.assertIn("readonly", text)
        self.assertEqual(hashlib.sha256(DASHBOARD_DB.read_bytes()).hexdigest(), before)


if __name__ == "__main__":
    unittest.main()
