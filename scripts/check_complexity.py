import json
import subprocess
import sys


def main() -> int:
    paths = sys.argv[1:] or ["codelens/"]
    output = subprocess.check_output(
        ["radon", "cc", *paths, "-n", "C", "-j", "--show-closures"],
        text=True,
    )
    results = json.loads(output)

    if any(results.values()):
        print("FAIL: Complexity limit exceeded or analysis error.")
        print(json.dumps(results, indent=2))
        return 1

    print("PASS: Radon complexity gate (CC <= 10).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
