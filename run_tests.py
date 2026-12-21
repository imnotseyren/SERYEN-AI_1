
"""
SERYEN AI — Test Runner

Runs the automated project tests.
"""

import subprocess
import sys


def main():
    print("=" * 45)
    print("SERYEN AI — AUTOMATED TESTS")
    print("=" * 45)

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        check=False,
    )

    if result.returncode == 0:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed. Check the output above.")

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
