
import unittest
import tempfile

from pathlib import Path

from main import calculate_sha256, collect_metadata


class TestDigitalEvidenceToolkit(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_file = Path(self.temp_dir.name) / "test.txt"
        self.test_file.write_text(
            "Original evidence content",
            encoding="utf-8"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_sha256_generation(self):
        result = calculate_sha256(self.test_file)

        self.assertEqual(len(result), 64)

    def test_same_file_same_hash(self):
        hash_one = calculate_sha256(self.test_file)
        hash_two = calculate_sha256(self.test_file)

        self.assertEqual(hash_one, hash_two)

    def test_modified_file_different_hash(self):
        original_hash = calculate_sha256(self.test_file)

        self.test_file.write_text(
            "Modified evidence content",
            encoding="utf-8"
        )

        modified_hash = calculate_sha256(self.test_file)

        self.assertNotEqual(original_hash, modified_hash)

    def test_metadata_collection(self):
        metadata = collect_metadata(self.test_file)

        self.assertEqual(metadata["file_name"], "test.txt")
        self.assertEqual(metadata["extension"], ".txt")
        self.assertIn("size_bytes", metadata)
        self.assertIn("modified_time_utc", metadata)


if __name__ == "__main__":
    unittest.main()
