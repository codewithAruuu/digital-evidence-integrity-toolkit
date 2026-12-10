
# Digital Evidence Integrity & Forensic Reporting Toolkit

## Overview

A Python-based educational digital forensics prototype
for collecting file metadata, calculating SHA-256 hashes,
recording evidence information and checking file integrity.

## Features

- File metadata collection
- SHA-256 hash calculation
- Evidence registration
- File integrity verification
- CSV evidence register
- JSON report generation

## Technologies

- Python 3
- hashlib
- pathlib
- csv
- json
- uuid

## How to Run

1. Install Python 3.
2. Clone or download this repository.
3. Open the project folder in VS Code.
4. Run:

   python main.py

## How to Test

1. Place a sample file inside the evidence folder.
2. Select option 1 to register it.
3. Save the Evidence ID.
4. Select option 2 to verify it.
5. Compare the original and current hashes.
6. For a controlled test, modify your sample file
   and verify it again.

## Limitations

This is an educational prototype, not a validated
forensic acquisition tool.

It does not independently establish authenticity,
chain of custody or legal admissibility. File-system
timestamps can be altered or interpreted differently
across operating systems.

Use only files you own or are authorised to examine.

## Author

ARPITA CHAKRABORTY

## Project Purpose

Created as a cybersecurity and digital forensics
learning project.

## Automated Testing

Automated unit tests are implemented using Python's built-in unittest framework.

### Test Coverage
- SHA-256 hash generation
- Hash consistency for unchanged files
- Detection of modified file contents
- File metadata collection

### Run Tests

```bash
python -m unittest discover -s tests -v
```

### Test Results

Four automated unit tests passed locally.
