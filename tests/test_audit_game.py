import tempfile
import unittest
from pathlib import Path

from scripts.audit_game import inventory


class GameInventoryTest(unittest.TestCase):
    def test_workspace_with_unicode_and_separate_generated_assets(self):
        with tempfile.TemporaryDirectory(prefix="Evolved (prueba) ") as temporary:
            root = Path(temporary)
            local = root / "original_game_2000"
            local.mkdir()
            (local / "edición (2000).ISO").write_bytes(b"synthetic")
            (root / "assets").mkdir()
            (root / "assets" / "hidden.dat").write_bytes(b"synthetic")
            prepared = root / "game"
            prepared.mkdir()
            (prepared / "manifest.txt").write_text("", encoding="ascii")
            (prepared / "version.txt").write_text("3\n", encoding="ascii")
            report = inventory(root)
            self.assertEqual(report["candidate_folders"], ["game", "original_game_2000"])
            self.assertEqual(report["prepared_data_markers"], [{"folder": "game", "version": 3}])
            self.assertEqual(report["media_files"],
                             [{"path": "original_game_2000/edición (2000).ISO", "bytes": 9}])


if __name__ == "__main__":
    unittest.main()
