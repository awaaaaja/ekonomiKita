import subprocess
import sys
import os

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable


def run_script(name):
    path = os.path.join(SCRIPTS_DIR, name)
    print(f"\n{'='*60}")
    print(f" Running: {name}")
    print(f"{'='*60}")
    result = subprocess.run([PYTHON, path], capture_output=False)
    return result.returncode == 0


def main():
    steps = [
        ("extract_data_fallback.py", "Extract dummy data"),
        ("transform_load.py", "Transform & Load"),
        ("data_quality.py", "Data Quality Check"),
    ]
    for script, desc in steps:
        print(f"\n>>> Step: {desc}")
        ok = run_script(script)
        if not ok:
            print(f"FAILED at: {desc}")
            sys.exit(1)
    print(f"\n{'='*60}")
    print(" Pipeline selesai: extract -> transform -> QC OK")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
