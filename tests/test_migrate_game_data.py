import importlib.util
from pathlib import Path
import tempfile
import unittest
import zlib

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "evolved" / "migrate_game_data.py"
spec = importlib.util.spec_from_file_location("migrate_game_data", SCRIPT)
migrate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migrate)

V3_TASK = [10, -1, -1, -1, 0.0, 0.0, -1, -1, 0]


class RulesTest(unittest.TestCase):
    def test_new_fields(self):
        rules = {"units": {
            "109": {"name": "RTWC", "tasks": []},
            "415": {"name": "STUMP", "tasks": []},
            "96": {"name": "HAWKX", "tasks": [list(V3_TASK)]},
        }}
        interface = {"units": {"109": {"obstruction": 0}}}
        graphics = {"846": {"name": "HAWKX_WN"}, "1595": {"name": "HAWKX_TN"}}
        migrate.upgrade_rules(rules, interface, graphics)
        units = rules["units"]
        self.assertEqual((units["109"]["obstruction"], units["415"]["obstruction"]), (0, 2))
        self.assertEqual((units["109"]["can_be_built_on"], units["415"]["can_be_built_on"]), (0, 1))
        self.assertEqual(units["96"]["tasks"][0][9:], [846, 1595])

    def test_refuses_tasks_of_another_version(self):
        rules = {"units": {"1": {"name": "X", "tasks": [V3_TASK + [1, 2]]}}}
        with self.assertRaises(ValueError):
            migrate.upgrade_rules(rules, {"units": {}}, {})


class SourceTest(unittest.TestCase):
    def folder(self, name="a.txt", body=b"abc", crc=None, version="3"):
        root = Path(tempfile.mkdtemp())
        (root / "a.txt").write_bytes(body)
        (root / "version.txt").write_text(version)
        crc = zlib.crc32(b"abc") if crc is None else crc
        (root / "manifest.txt").write_text(f"{crc:08x} 3 {name}\n")
        return root

    def test_accepts_whole_folder(self):
        self.assertEqual(migrate.check_source(self.folder()), ["a.txt"])

    def test_refuses_damage_version_and_escape(self):
        for bad in (self.folder(body=b"abd"), self.folder(version="4"), self.folder(name="../a.txt")):
            with self.assertRaises(ValueError):
                migrate.check_source(bad)


if __name__ == "__main__":
    unittest.main()
