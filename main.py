
import hashlib
import csv
import json
import uuid

from pathlib import Path
from datetime import datetime, timezone


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).parent
EVIDENCE_DIR = BASE_DIR / "evidence"
REPORTS_DIR = BASE_DIR / "reports"

REGISTER_FILE = REPORTS_DIR / "evidence_register.csv"

EVIDENCE_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

CSV_FIELDS = [
    "evidence_id",
    "file_name",
    "relative_path",
    "sha256",
    "size_bytes",
    "modified_time_utc",
    "recorded_at_utc"
]


# -----------------------------------
# DATE AND TIME
# -----------------------------------

def current_time():
    return datetime.now(timezone.utc).isoformat()


# -----------------------------------
# FILE VALIDATION
# -----------------------------------

def get_evidence_file(user_path):

    root = EVIDENCE_DIR.resolve()
    file_path = (EVIDENCE_DIR / user_path).resolve()

    try:
        file_path.relative_to(root)
    except ValueError:
        raise ValueError("File must be inside the evidence folder.")

    if not file_path.exists():
        raise FileNotFoundError("File does not exist.")

    if not file_path.is_file():
        raise ValueError("The selected path is not a file.")

    return file_path


# -----------------------------------
# SHA-256 HASH CALCULATION
# -----------------------------------

def calculate_sha256(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# -----------------------------------
# METADATA COLLECTION
# -----------------------------------

def collect_metadata(file_path):

    info = file_path.stat()

    return {
        "file_name": file_path.name,
        "extension": file_path.suffix,
        "size_bytes": info.st_size,
        "modified_time_utc": datetime.fromtimestamp(
            info.st_mtime, timezone.utc
        ).isoformat(),
        "ctime_platform_dependent_utc": datetime.fromtimestamp(
            info.st_ctime, timezone.utc
        ).isoformat(),
        "accessed_time_utc": datetime.fromtimestamp(
            info.st_atime, timezone.utc
        ).isoformat()
    }


# -----------------------------------
# EVIDENCE REGISTER
# -----------------------------------

def initialise_register():

    if not REGISTER_FILE.exists():

        with open(
            REGISTER_FILE, "w", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file, fieldnames=CSV_FIELDS
            )

            writer.writeheader()


def save_evidence(record):

    initialise_register()

    with open(
        REGISTER_FILE, "a", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=CSV_FIELDS
        )

        writer.writerow(record)


def load_evidence():

    initialise_register()

    with open(
        REGISTER_FILE, "r", newline="", encoding="utf-8"
    ) as file:

        return list(csv.DictReader(file))


# -----------------------------------
# JSON REPORT GENERATION
# -----------------------------------

def generate_report(report_name, report_data):

    report_path = REPORTS_DIR / report_name

    with open(
        report_path, "w", encoding="utf-8"
    ) as file:

        json.dump(
            report_data,
            file,
            indent=4
        )

    return report_path


# -----------------------------------
# REGISTER NEW EVIDENCE
# -----------------------------------

def register_evidence():

    print("\n--- REGISTER DIGITAL EVIDENCE ---")
    print("Enter a file name from the evidence folder.")
    print("Example: sample.txt")

    user_path = input("File name: ").strip()

    try:

        file_path = get_evidence_file(user_path)

        metadata = collect_metadata(file_path)
        file_hash = calculate_sha256(file_path)

        evidence_id = str(uuid.uuid4())

        relative_path = file_path.relative_to(
            EVIDENCE_DIR.resolve()
        ).as_posix()

        record = {
            "evidence_id": evidence_id,
            "file_name": file_path.name,
            "relative_path": relative_path,
            "sha256": file_hash,
            "size_bytes": metadata["size_bytes"],
            "modified_time_utc": metadata["modified_time_utc"],
            "recorded_at_utc": current_time()
        }

        save_evidence(record)

        report = {
            "project": "Digital Evidence Integrity Toolkit",
            "report_type": "Evidence Registration",
            "generated_at_utc": current_time(),
            "evidence_id": evidence_id,
            "metadata": metadata,
            "sha256": file_hash,
            "note": (
                "Educational prototype. "
                "Metadata and hashes do not independently "
                "establish authenticity or chain of custody."
            )
        }

        report_path = generate_report(
            evidence_id + "_registration.json",
            report
        )

        print("\nEvidence registered successfully!")
        print("Evidence ID:", evidence_id)
        print("SHA-256:", file_hash)
        print("Report:", report_path.name)

    except (ValueError, FileNotFoundError, OSError) as error:

        print("Error:", error)


# -----------------------------------
# VERIFY EVIDENCE INTEGRITY
# -----------------------------------

def verify_evidence():

    print("\n--- VERIFY EVIDENCE INTEGRITY ---")

    records = load_evidence()

    if not records:
        print("No registered evidence found.")
        return

    evidence_id = input("Enter Evidence ID: ").strip()

    record = next(
        (
            item for item in records
            if item["evidence_id"] == evidence_id
        ),
        None
    )

    if record is None:
        print("Evidence ID not found.")
        return

    try:

        file_path = get_evidence_file(
            record["relative_path"]
        )

        current_hash = calculate_sha256(file_path)

        original_hash = record["sha256"]

        is_match = current_hash == original_hash

        status = (
            "HASH MATCH"
            if is_match
            else "HASH MISMATCH"
        )

        report = {
            "project": "Digital Evidence Integrity Toolkit",
            "report_type": "Integrity Verification",
            "generated_at_utc": current_time(),
            "evidence_id": evidence_id,
            "file_name": file_path.name,
            "original_sha256": original_hash,
            "current_sha256": current_hash,
            "verification_result": status,
            "note": (
                "A matching hash indicates that the file's "
                "current contents match the registered hash. "
                "It does not prove the file's origin or authenticity."
            )
        }

        report_path = generate_report(
            evidence_id + "_verification.json",
            report
        )

        print("\nVerification result:", status)
        print("Original hash:", original_hash)
        print("Current hash:", current_hash)
        print("Report:", report_path.name)

    except (ValueError, FileNotFoundError, OSError) as error:

        print("Error:", error)


# -----------------------------------
# VIEW EVIDENCE REGISTER
# -----------------------------------

def view_register():

    print("\n--- EVIDENCE REGISTER ---")

    records = load_evidence()

    if not records:
        print("No evidence registered yet.")
        return

    for record in records:

        print("\nEvidence ID:", record["evidence_id"])
        print("File:", record["file_name"])
        print("SHA-256:", record["sha256"])
        print("Recorded:", record["recorded_at_utc"])


# -----------------------------------
# MAIN MENU
# -----------------------------------

def main():

    initialise_register()

    while True:

        print("\n===================================")
        print(" DIGITAL EVIDENCE TOOLKIT")
        print("===================================")

        print("1. Register Digital Evidence")
        print("2. Verify Evidence Integrity")
        print("3. View Evidence Register")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_evidence()

        elif choice == "2":
            verify_evidence()

        elif choice == "3":
            view_register()

        elif choice == "4":
            print("Exiting application.")
            break

        else:
            print("Invalid choice. Try again.")
        
if __name__ == "__main__":
    main()
        python -m unittest discover -s tests -v
