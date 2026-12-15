# FileSentinel

![Tests](https://github.com/tiro-college/filesentinel/actions/workflows/tests.yml/badge.svg)

FileSentinel is like a security guard for your folders: it looks over your files and tells you if any file has been added, modified or deleted.
Under the hood, it is a Python-based file integrity monitor that compares SHA-256 hashes against a saved baseline. 

## Why I built this

I built FileSentinel to strengthen my Python skills through a practical project involving file handling, cryptographic hashing, JSON data handling, automated testing and continuous integration. I chose a file monitoring system because it combines all these. A file integrity system is also useful because files can change without anyone noticing, accidentally or deliberately through tampering or malware. In such cases the user may not have anything to make them aware. FileSentinel comes in handy to help spot these changes whether small or big.

## Features

- **Baseline initialization**: The `init` command scans a directory, calculates SHA-256 hashes for its files, and saves them as a baseline.
- **Change detection**: The `check` command compares the current directory against the saved baseline and detects:
    - Added files
    - Modified files
    - Deleted files
- **JSON reporting**: Generates a JSON report containing detected changes, the total number of changes, and a UTC timestamp.
- **Recursive scanning**: Monitors files in nested directories.
- **Baseline safeguards**: Prevents users from placing the baseline inside the monitored directory.
- **Overwrite protection**: `init` will not replace an existing baseline, so a trusted baseline can't be overwritten by accident.
- **Automated testing**: Includes 22 unit and integration tests using Python's `unittest` framework.
- **Continuous integration**: GitHub Actions automatically runs the test suite when changes are pushed.

## Requirements

- Python 3.9 or later
- No external Python packages required. FileSentinel uses Python's standard library.
- Works on Windows, macOS, Linux

## Installation

Clone the repository and move into the project folder:

```
git clone https://github.com/tiro-college/filesentinel.git
cd filesentinel
```

> **Note:** The commands in this README use `py`, the Python launcher on Windows. On macOS and Linux, use `python3` instead.

## Usage

### Create a baseline

```
py monitor.py init <folder_path> <baseline_path>
```

Scans the folder and saves the SHA-256 hash of every file to the baseline file. Store the baseline outside the monitored folder.

### Check for changes

```
py monitor.py check <folder_path> <baseline_path>
```

Scans the folder again, compares it against the baseline, and saves a JSON report next to the baseline (for example, `baseline.json` produces `baseline.report.json`).

### Example

After creating a baseline for `sample_files`, I edited `example.txt`, added `added.txt` and deleted `test.txt`:

```
> py monitor.py init sample_files demo_baseline.json
Initializing FileSentinel...
Baseline created successfully!

> py monitor.py check sample_files demo_baseline.json
Checking file integrity...
Added: ['added.txt']
Modified: ['example.txt']
Deleted: ['test.txt']
```

Generated report (`demo_baseline.report.json`):

```json
{
    "added": [
        "added.txt"
    ],
    "modified": [
        "example.txt"
    ],
    "deleted": [
        "test.txt"
    ],
    "total_changes": 3,
    "timestamp": "2026-12-14T23:15:56.214475+00:00"
}
```

## Design decisions

- **Why SHA-256?** When FileSentinel scans a file, it calculates its SHA-256 hash and stores it in the baseline. During a later scan, it calculates the hash again and compares the two values. SHA-256 provides a reliable cryptographic hash for detecting changes in file contents. Even a small modification produces a different hash. SHA-256 was preferred over other methods such as MD5 and SHA-1 as it is more secure because it is significantly more resistant to collision attacks. It is good to be mindful of attacks as an attacker who could create a malicious file with the same hash as the original could swap it in, and FileSentinel would never notice.
- **Why must the baseline live outside the monitored folder?** Storing the baseline inside the monitored directory would cause FileSentinel to detect its own baseline as a new file. Keeping it outside avoids this problem. Additionally the baseline must be separate because it is the trusted reference point. If an attacker can modify both the monitored files and their reference hashes, FileSentinel can no longer reliably detect tampering.
- **Why can't ```init``` overwrite an existing baseline?** The baseline is the original reference point for detecting file changes. Once created, it should remain unchanged unless someone deliberately decides to establish a new reference. ```init``` establishes trust; ```check``` verifies trust. Allowing ```init``` to overwrite an existing baseline means if someone re-ran ```init``` after files were tampered with, the tampered state would become the new "normal," and every later check would report nothing.
- **Why separate CLI error handling from helper functions?** The ```main()``` function handles user-facing command-line errors, while helper functions focus on specific operations. Helpers like load_baseline raise exceptions so the caller decides what to do, and ```main()``` catches them and prints readable messages.

## How it works

1. **File hashing:** FileSentinel uses Python's ```hashlib``` library to calculate SHA-256 hashes. Files are read in 8 KB chunks rather than loaded entirely into memory.
2. **Directory scanning:** Python's ```pathlib``` recursively traverses the monitored directory and identifies files.
3. **Baseline creation:** File paths and their corresponding hashes are stored in a JSON file. Paths are stored relative to the monitored folder, with forward slashes (```relative_to(folder).as_posix()```), so the baseline still works if the folder is moved or checked on another OS..
4. **Comparison:** A new scan is compared against the original baseline to identify added, modified, and deleted files.
5. **Reporting:** Detected changes are organized into a report dictionary and exported as a formatted JSON file.

## Running the tests

Run the complete test suite using:
```
py -m unittest discover -s tests
```
The project currently includes 22 automated tests covering:

- SHA-256 hashing
- Recursive directory scanning
- Baseline creation and loading
- Added, modified, and deleted file detection
- JSON report generation
- Invalid directories and missing or invalid baselines
- Command-line argument handling
- End-to-end initialization and integrity checks
- Checks where no changes are detected
- Baseline location safeguards

## Future improvements

- Implement nonzero exit codes for failed commands to improve automation and scripting support.
- Add configurable file exclusions and directory ignore patterns.
- Add report history so users can retain and compare results from multiple scans.
- Improve command-line usability with a dedicated help interface. Use argparse for built-in --help and argument validation.

## Author

Built by [Tiro College](https://github.com/tiro-college). [LinkedIn](https://www.linkedin.com/in/tiro-college)
