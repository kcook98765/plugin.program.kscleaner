"""Test the video analyzer's Analyze Table action with synthetic data only."""
import ast
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest


class ConnectorStub:
    """Route the MySQL query branch through SQLite without rewriting SQL."""

    def __init__(self, connection):
        self.connection = connection

    def cursor(self):
        cursor = self.connection.cursor()
        return SimpleNamespace(
            execute=cursor.execute, fetchall=cursor.fetchall,
            commit=self.connection.commit, close=cursor.close,
        )

    def close(self):
        self.connection.close()


class ActorLinkAnalysisTest(unittest.TestCase):
    def check_report(self, dbtype, links, expected):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "video.db"
            report = Path(tmp) / "report.db"

            with sqlite3.connect(video) as db:
                db.executescript("""
                    CREATE TABLE actor(actor_id);
                    INSERT INTO actor VALUES (21);
                    CREATE TABLE actor_link(actor_id, media_id, media_type);
                    CREATE TABLE movie(idMovie);
                    INSERT INTO movie VALUES (91);
                    CREATE TABLE episode(idEpisode);
                    INSERT INTO episode VALUES (92);
                    CREATE TABLE seasons(idSeason);
                    INSERT INTO seasons VALUES (93);
                    CREATE TABLE tvshow(idShow);
                    CREATE TABLE musicvideo(idMVideo);
                """)
                db.executemany(
                    "INSERT INTO actor_link VALUES (?,?,?)",
                    [(21, 91, "movie"), (21, 92, "episode"), (21, 93, "season")] + links,
                )

            def open_video(mode):
                connection = sqlite3.connect(video)
                return ConnectorStub(connection) if mode == "mysql" else connection

            rendered = []

            def capture_report(table, header, counts):
                self.assertEqual(table, "actor_link")
                self.assertTrue(header)
                self.assertEqual(counts, ("0", str(len(expected))))
                with sqlite3.connect(report) as db:
                    rows = db.execute(
                        "SELECT actor_id, media_id, media_type, comments FROM vdb_temp"
                    ).fetchall()
                rendered.extend(
                    (actor, media, kind, comment.split("table ", 1)[1].split()[0])
                    for actor, media, kind, comment in rows
                )

            # Load production handlers without Kodi's import-time initialization.
            source = Path(__file__).resolve().parents[1] / "resources/lib/vanalyze.py"
            program = ast.parse(source.read_text(encoding="utf-8-sig"))
            names = {"vanalfMenu", "vdbAnalysis", "getCounts", "getHeader"}
            program.body = [node for node in program.body
                            if isinstance(node, ast.FunctionDef) and node.name in names]

            def reraise():
                raise

            namespace = {
                "xbmc": SimpleNamespace(log=lambda *_: None, LOGDEBUG=0),
                "xbmcgui": SimpleNamespace(Dialog=lambda: SimpleNamespace(select=lambda *_: 0)),
                "translate": str,
                "settings": lambda _: "blue",
                "openKodiDB": open_video,
                "openKscleanDB": lambda: sqlite3.connect(report),
                "tempDisplay": capture_report,
                "printexception": reraise,
                "kgenlogUpdate": lambda *_: None,
            }
            exec(compile(program, str(source), "exec"), namespace)
            before = video.read_bytes()
            namespace["vanalfMenu"]("actor_link", dbtype)
            self.assertEqual(video.read_bytes(), before)
            self.assertCountEqual(rendered, expected)

    def test_missing_season_with_valid_actor(self):
        for mode in ("local", "mysql"):
            with self.subTest(mode=mode):
                self.check_report(mode, [(21, 802, "season")], [(21, 802, "season", "seasons")])

    def test_missing_movie_actor_episode_and_season_are_distinct(self):
        for mode in ("local", "mysql"):
            with self.subTest(mode=mode):
                self.check_report(
                    mode,
                    [(71, 91, "movie"), (21, 801, "movie"), (21, 802, "season"), (21, 803, "episode")],
                    [(71, 91, "movie", "actor"), (21, 801, "movie", "movie"),
                     (21, 802, "season", "seasons"), (21, 803, "episode", "episode")],
                )


if __name__ == "__main__":
    unittest.main()
