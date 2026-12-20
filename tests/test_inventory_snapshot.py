import tempfile
import unittest
from pathlib import Path

from ce.snapshot_store import is_suspicious_shrink, load_snapshot, save_snapshot


class InventorySnapshotTests(unittest.TestCase):
    def test_roundtrip_and_deterministic_gzip(self):
        items = [{"id": "a", "title": "标题 A", "n": 1}, {"id": "b", "title": "标题 B", "n": 2}]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "inventory-snapshot.json.gz"
            save_snapshot(path, items)
            first = path.read_bytes()
            self.assertEqual(load_snapshot(path), items)
            save_snapshot(path, items)
            self.assertEqual(path.read_bytes(), first)
            self.assertEqual(load_snapshot(Path(td) / "missing.json.gz"), [])
            path.write_bytes(b"not-gzip")
            self.assertEqual(load_snapshot(path), [])

    def test_shrink_guard(self):
        self.assertTrue(is_suspicious_shrink(717, 161))
        self.assertTrue(is_suspicious_shrink(100, 84))
        self.assertFalse(is_suspicious_shrink(100, 85))
        self.assertFalse(is_suspicious_shrink(10, 1))
        self.assertFalse(is_suspicious_shrink(0, 0))


if __name__ == "__main__":
    unittest.main()
