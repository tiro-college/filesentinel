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

