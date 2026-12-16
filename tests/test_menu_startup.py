"""Exercise the startup menu with fake Kodi APIs and no real library."""
import ast
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock


def load_menu(env):
    # The production module launches Kodi work at import time. Isolate only
    # the function under test so these checks need neither Kodi nor MySQL.
    source = Path(__file__).resolve().parents[1] / "resources/lib/menu.py"
    node = next(n for n in ast.parse(source.read_bytes()).body
                if isinstance(n, ast.FunctionDef) and n.name == "displayMenu")
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), env)
    return env["displayMenu"]


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.video, self.music, self.logs = Mock(), Mock(), Mock()
        for conn in (self.video, self.music, self.logs):
            conn.execute.return_value.fetchone.return_value = (0,)
        self.reported = []
        self.dialog = Mock()
        self.dialog.select.return_value = -1
        self.env = dict(
            translate=str, settings=lambda _: "local",
            openKodiDB=Mock(return_value=self.video),
            openKodiMuDB=Mock(return_value=self.music),
            openKscleanDB=Mock(return_value=self.logs),
            xbmc=SimpleNamespace(log=Mock(), LOGDEBUG=0, LOGWARNING=2, LOGERROR=3),
            xbmcgui=SimpleNamespace(Dialog=lambda: self.dialog),
            printexception=lambda: self.reported.append(sys.exc_info()[1]),
        )

    def test_first_open_failure_shows_existing_error(self):
        error = OSError("cannot open video database")
        self.env["openKodiDB"].side_effect = error
        load_menu(self.env)()
        self.assertEqual(self.reported, [error])
        self.dialog.ok.assert_called_once_with("30308", "30309 30310")
        self.env["openKodiMuDB"].assert_not_called()

    def test_partial_open_return_closes_video(self):
        self.env["openKodiMuDB"].return_value = None
        load_menu(self.env)()
        self.video.close.assert_called_once()
        self.env["openKscleanDB"].assert_not_called()
        self.dialog.select.assert_not_called()
        self.dialog.ok.assert_not_called()

    def test_wrong_schema_keeps_primary_error_and_closes_resources(self):
        wrong = sqlite3.connect(":memory:")
        wrong.execute("CREATE TABLE unrelated (id INTEGER)")
        self.video.execute.side_effect = wrong.execute
        self.video.close.side_effect = wrong.close
        self.logs.close.side_effect = RuntimeError("injected close failure")
        load_menu(self.env)()
        self.assertEqual(len(self.reported), 1)
        self.assertIsInstance(self.reported[0], sqlite3.OperationalError)
        self.assertIn("no such table: movie", str(self.reported[0]))
        self.dialog.ok.assert_called_once_with("30308", "30309 30310")
        self.dialog.select.assert_not_called()
        for conn in (self.video, self.music, self.logs):
            conn.close.assert_called_once()

    def test_healthy_menu_can_cancel_and_closes_resources(self):
        load_menu(self.env)()
        self.dialog.select.assert_called_once()
        self.dialog.ok.assert_not_called()
        self.assertEqual(self.reported, [])
        for conn in (self.video, self.music, self.logs):
            conn.close.assert_called_once()

    def test_mysql_cursor_failure_closes_acquired_cursor_and_connections(self):
        self.env["settings"] = lambda key: "mysql" if key in ("dbtype", "mudbtype") else "false"
        cursor = self.video.cursor.return_value
        cursor.fetchone.return_value = (0,)
        primary = RuntimeError("music cursor acquisition failed")
        self.music.cursor.side_effect = primary
        load_menu(self.env)()
        self.assertEqual(self.reported, [primary])
        cursor.close.assert_called_once()
        for conn in (self.video, self.music, self.logs):
            conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
