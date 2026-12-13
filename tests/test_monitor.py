
import unittest
from monitor import compare_scans
from monitor import hash_file
from pathlib import Path
import tempfile
from datetime import datetime, timezone
from monitor import save_report



class TestCompareScans(unittest.TestCase):

    def test_added_file(self):
        old_hashes = {"notes.txt": "abc123"}
        new_hashes = {
            "notes.txt": "abc123",
            "report.txt": "xyz789"
        }

        added, modified, deleted = compare_scans(
            old_hashes, new_hashes
        )

        self.assertEqual(added, ["report.txt"])
        self.assertEqual(modified, [])
        self.assertEqual(deleted, [])

    def test_modified_file(self):
        old_hashes = {
            "notes.txt" : "abc123" 
        }
        new_hashes = {
            "notes.txt" : "xyz789"
        }

        added, modified, deleted = compare_scans(
            old_hashes, new_hashes
        )

        self.assertEqual(added, [])
        self.assertEqual(modified, ["notes.txt"])
        self.assertEqual(deleted, [])

    def test_deleted_file(self):
        old_hashes = {
            "notes.txt": "abc123", 
            "report.txt": "xyz789"
        }
        new_hashes = {
            "notes.txt" : "abc123"
        }
        
        added, modified, deleted = compare_scans(
        old_hashes, new_hashes
        )
        
        self.assertEqual(added, [])
        self.assertEqual(modified, [])
        self.assertEqual(deleted, ["report.txt"])

    def test_no_changes(self):
        old_hashes = {
            "notes.txt": "abc123",
            "program.py": "def456"
        }

        new_hashes = {
            "notes.txt": "abc123",
            "program.py": "def456"
        }

        added, modified, deleted = compare_scans(
        old_hashes, new_hashes
        )

        self.assertEqual(added, [])
        self.assertEqual(modified, [])
        self.assertEqual(deleted, [])


class TestHashFile(unittest.TestCase):

    def test_hash_changes_when_content_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            test_file = Path(folder) / "hello.txt"

            test_file.write_text("Hello")
            first_hash = hash_file(test_file)

            test_file.write_text("Goodbye")
            second_hash = hash_file(test_file)

        self.assertNotEqual(first_hash, second_hash)

    def test_correct_sha256(self):
        with tempfile.TemporaryDirectory() as folder:
            test_file = Path(folder) / "hello.txt"

            test_file.write_text("Hello")

            hash_num = hash_file(test_file)

        self.assertEqual(hash_num, "185f8db32271fe25f561a6fc938b2e264306ec304eda518007d1764826381969")
    
from monitor import scan_directory

class TestScanDirectory(unittest.TestCase):

    def test_scans_multiple_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            (root / "hello.txt").write_text("Hello")
            (root / "notes.txt").write_text("Some notes")

            documents = root / "documents"
            documents.mkdir()
            (documents / "report.txt").write_text("Report contents")

            results = scan_directory(root)

            self.assertIn("hello.txt", results)
            self.assertIn("notes.txt", results)
            self.assertIn("documents/report.txt", results)
            self.assertEqual(
                results["hello.txt"],
                hash_file(root / "hello.txt")
            )
            self.assertEqual(
                results["documents/report.txt"],
                hash_file(documents / "report.txt")
            )
            self.assertEqual(len(results), 3)

from monitor import load_baseline
import json
class TestLoadBaseline(unittest.TestCase):

    def test_missing_baseline(self):
        with tempfile.TemporaryDirectory() as folder:
            missing_file = Path(folder) / "nonexistent.json"

            with self.assertRaises(FileNotFoundError):
                load_baseline(missing_file)

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            invalid_file = Path(folder) / "invalid.json"

            invalid_file.write_text("This is not valid JSON!")

            with self.assertRaises(json.JSONDecodeError):
                load_baseline(invalid_file) 

from unittest.mock import patch
from monitor import main

class TestMain(unittest.TestCase):

    def test_no_command(self):
        with patch("sys.argv", ["monitor.py"]):
            with patch("builtins.print") as mock_print:
                main()

            mock_print.assert_called_once_with(
                "Please provide a command."
            )

    def test_unknown_command(self):
        with patch("sys.argv", ["monitor.py", "banana"]):
            with patch("builtins.print") as mock_print:
                main()

            mock_print.assert_called_once_with(
                "Unknown command"
            ) 

    def test_check_missing_baseline(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            monitored = root / "monitored"
            monitored.mkdir()

            baseline = root / "baseline.json"

            with patch("sys.argv", ["monitor.py", "check", str(monitored), str(baseline)]):
                with patch("monitor.load_baseline", side_effect=FileNotFoundError):
                    with patch("builtins.print") as mock_print:
                        main()

        mock_print.assert_any_call("Checking file integrity...")  
        mock_print.assert_any_call("Error: No baseline found\n 'Run py monitor.py init' first")

    def test_check_invalid_json(self):
        error = json.JSONDecodeError("Invalid JSON", "invalid", 0)

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            monitored = root / "monitored"
            monitored.mkdir()

            baseline = root / "baseline.json"

            with patch("sys.argv", ["monitor.py", "check", str(monitored), str(baseline)]):
                with patch("monitor.load_baseline", side_effect=error):
                    with patch("builtins.print") as mock_print:
                        main()

        mock_print.assert_any_call(
            "Checking file integrity..."
        )
        mock_print.assert_any_call(
            "Error: Baseline file contains invalid JSON."
        )

    def test_invalid_arguments(self):

        with patch("sys.argv", ["monitor.py", "check", "sample_files"]):
            with patch("builtins.print") as mock_print:
                main()

        mock_print.assert_any_call("Error: Invalid number of arguments.")
        mock_print.assert_any_call("Usage: py monitor.py <init|check> <folder_path> <baseline_path>")

    def test_init_invalid_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            missing_folder = root / "nonexistent"
            baseline = root / "baseline.json"

            with patch("sys.argv", ["monitor.py", "init", str(missing_folder), str(baseline)]):
                with patch("builtins.print") as mock_print:
                    main()

            mock_print.assert_any_call("Error: Invalid directory.")
            self.assertFalse(baseline.exists())

    def test_check_invalid_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            missing_folder = root / "nonexistent"
            baseline = root / "baseline.json"

            with patch("sys.argv", ["monitor.py", "check", str(missing_folder), str(baseline)]):
                with patch("monitor.load_baseline") as mock_load:
                    with patch("builtins.print") as mock_print:
                        main()
                
            mock_load.assert_not_called()    
            mock_print.assert_any_call("Error: Invalid directory.")

    def test_init_baseline_inside_monitored_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            monitored = root / "monitored"
            monitored.mkdir()

            baseline = monitored / "baseline.json"

            with patch("sys.argv", ["monitor.py", "init", str(monitored), str(baseline)]):
                with patch("builtins.print") as mock_print:
                    main()

            mock_print.assert_any_call("Error: Baseline cannot be inside the monitored directory.")
            self.assertFalse(baseline.exists())




    def test_check_baseline_inside_monitored_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            monitored = root / "monitored"
            monitored.mkdir()

            baseline = monitored / "baseline.json"

            with patch("sys.argv", [
                "monitor.py",
                "check",
                str(monitored),
                str(baseline)
            ]):
                with patch("monitor.load_baseline") as mock_load:
                    with patch("builtins.print") as mock_print:
                        main()

        mock_print.assert_any_call("Error: Baseline cannot be inside the monitored directory.")    
        mock_load.assert_not_called()
        
      
    def test_check_no_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            monitored = root / "monitored"
            monitored.mkdir()

            baseline = root / "baseline.json"

            (monitored / "notes.txt").write_text("Hello")

            with patch("sys.argv", ["monitor.py", "init", str(monitored), str(baseline)]):
                with patch("builtins.print") as mock_print:
                    main()

            self.assertTrue(baseline.is_file())

            with patch("sys.argv", ["monitor.py", "check", str(monitored), str(baseline)]):
                with patch("builtins.print") as mock_print:
                    main()
  
            mock_print.assert_any_call("Added:", [])
            mock_print.assert_any_call("Modified:", [])
            mock_print.assert_any_call("Deleted:", [])

   
            report_path = baseline.with_suffix(".report.json")

            self.assertTrue(report_path.is_file())

            with open(report_path, "r") as file:
                saved_report = json.load(file)

            self.assertEqual(saved_report["added"], [])
            self.assertEqual(saved_report["modified"], [])
            self.assertEqual(saved_report["deleted"], [])
            self.assertEqual(saved_report["total_changes"], 0)
            self.assertIn("timestamp", saved_report)


class TestIntegration(unittest.TestCase):
     
    def test_complete_workflow(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            monitored = root / "monitored"
            monitored.mkdir()

            baseline = root / "baseline.json"

            (monitored / "notes.txt").write_text("Original notes")
            (monitored / "old.txt").write_text("Old contents")

            with patch("sys.argv", [
                "monitor.py",
                "init",
                str(monitored),
                str(baseline)
            ]):
                with patch("builtins.print"):
                    main()

            self.assertTrue(baseline.is_file())

            original_baseline = baseline.read_text()

            (monitored / "notes.txt").write_text("Updated notes")
            (monitored / "old.txt").unlink()
            (monitored / "new.txt").write_text("New contents")

            with patch("sys.argv", ["monitor.py", "check", str(monitored), str(baseline)]):
                with patch("builtins.print") as mock_print:
                    main()

            report_path = baseline.with_suffix(".report.json")
            self.assertTrue(report_path.is_file())
            
            with open(report_path, "r") as file:
                saved_report = json.load(file)

                

            mock_print.assert_any_call("Added:", ["new.txt"])
            mock_print.assert_any_call("Modified:", ["notes.txt"])
            mock_print.assert_any_call("Deleted:", ["old.txt"])
            self.assertEqual(baseline.read_text(), original_baseline)
            self.assertEqual(saved_report["added"], ["new.txt"])
            self.assertEqual(saved_report["modified"], ["notes.txt"])
            self.assertEqual(saved_report["deleted"], ["old.txt"])
            self.assertEqual(saved_report["total_changes"], 3)
            
            
from monitor import create_report

class TestCreateTrport(unittest.TestCase):

    def test_create_report(self):
        added = ["new.txt", "hello.txt"]
        modified = ["notes.txt"]
        deleted = ["old.txt", "report.txt"]

        report = create_report(added, modified, deleted)

        self.assertEqual(
            report["added"], added
        )
        self.assertEqual(
            report["modified"], modified
        )
        self.assertEqual(
            report["deleted"], deleted
        )
        self.assertEqual(
            report["total_changes"], 5
        )
        self.assertIn("timestamp", report)
        timestamp = datetime.fromisoformat(report["timestamp"])
        self.assertIsNotNone(timestamp.tzinfo)

class TestSaveReport(unittest.TestCase):

    def test_save_report(self):
        with tempfile.TemporaryDirectory() as folder:
            output_file = Path(folder) / "report.json"

            report = {
                "added" : ["new.txt"],
                "modified" : ["notes.txt"],
                "deleted" : [],
                "total_changes" : 2
            }

            save_report(report, output_file)

            with open(output_file, "r") as file:
                loaded_report = json.load(file)

            self.assertEqual(
                loaded_report, report
            )


if __name__ == "__main__":
    unittest.main()
