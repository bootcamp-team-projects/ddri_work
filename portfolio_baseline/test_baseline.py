import tempfile, unittest
from pathlib import Path
from demand_baseline import load,evaluate

class BaselineTests(unittest.TestCase):
    def fixture(self, text):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path=Path(directory.name)/"data.csv"
        path.write_text("station_id,timestamp,rentals\n"+text,encoding="utf-8")
        return path
    def test_time_split(self):
        path=self.fixture("a,2026-01-01T08:00:00,10\na,2026-01-02T08:00:00,10\na,2026-01-03T08:00:00,20\n")
        result=evaluate(load(path))
        self.assertEqual(result["train_rows"],2)
        self.assertEqual(result["test_rows"],1)
        self.assertEqual(result["mae"],10)
    def test_duplicate_rejected(self):
        path=self.fixture("a,2026-01-01T08:00:00,10\na,2026-01-01T08:00:00,10\n")
        with self.assertRaises(ValueError): load(path)
    def test_negative_rejected(self):
        path=self.fixture("a,2026-01-01T08:00:00,-1\n")
        with self.assertRaises(ValueError): load(path)
    def test_timestamp_split_groups_same_time(self):
        path=self.fixture("a,2026-01-01T08:00:00,10\nb,2026-01-01T08:00:00,20\na,2026-01-02T08:00:00,10\nb,2026-01-02T08:00:00,20\n")
        result=evaluate(load(path))
        self.assertEqual(result["train_rows"],2)
        self.assertEqual(result["test_rows"],2)
        self.assertEqual(result["rmse"],0)
