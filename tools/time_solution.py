"""
Measure the running times
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "test_case_generator"))
import generator  # noqa: E402

LIMIT = 1.0
ACC = os.path.join(ROOT, "submissions", "accepted")
BRUTE = [sys.executable, os.path.join(ROOT, "submissions", "run_time_error", "brute_force.py")]
BIG = os.path.join(ROOT, "data", "secret", "20_large_random_a.in")


def run(cmd, text=None, path=None, timeout=60):
    """Return (seconds, status, output)."""
    data = text.encode() if text is not None else open(path, "rb").read()
    start = time.perf_counter()
    try:
        r = subprocess.run(cmd, input=data, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return timeout, "TIMEOUT", ""
    secs = time.perf_counter() - start
    if r.returncode != 0:
        err = r.stderr.decode(errors="replace").strip().splitlines()
        return secs, "CRASH", err[-1] if err else ""
    return secs, "ok", r.stdout.decode().strip()


def main():
    print("Part 1: accepted solutions on %s (best of 3)" % os.path.basename(BIG))
    with open(BIG) as f:
        n = int(f.readline())
    print("  n = %d, time limit %.1f s\n" % (n, LIMIT))
    solutions = [("Python  solution.py", [sys.executable, os.path.join(ACC, "solution.py")])]
    if shutil.which("g++"):
        exe = os.path.join(tempfile.mkdtemp(prefix="awkward_time_"), "solution")
        subprocess.run(["g++", "-O2", "-std=c++17", "-w", "-o", exe,
                        os.path.join(ACC, "solution.cpp")], check=True)
        solutions.insert(0, ("C++     solution.cpp", [exe]))
    else:
        print("  (g++ not found: C++ solution skipped)\n")
    for name, cmd in solutions:
        times = [run(cmd, path=BIG)[0] for _ in range(3)]
        print("  %-22s best %7.1f ms   (%.0f%% of the limit)"
              % (name, min(times) * 1000, 100 * min(times) / LIMIT))

    print("\n brute_force.py")
    print("  random graphs (fixed seed):")
    for n in (16, 18, 20, 22, 24):
        a = generator.case_random(n, 1000 + n)
        text = "%d\n%s\n" % (n, " ".join(map(str, a)))
        secs, status, out = run(BRUTE, text=text, timeout=30)
        verdict = "ok" if status == "ok" and secs <= LIMIT else ("TLE" if status == "ok" else status)
        print("    n = %2d   %6.2f s   %s" % (n, secs, verdict))
    print("  existing tests:")
    for name in ("sample/2", "secret/06_handcrafted_tricky_12", "secret/08_small_random_b",
                 "secret/09_small_odd_cycles", "secret/10_medium_random",
                 "secret/14_large_chain_2cycle"):
        path = os.path.join(ROOT, "data", name + ".in")
        with open(path) as f:
            n = int(f.readline())
        with open(path[:-3] + ".ans") as f:
            expected = f.read().strip()
        secs, status, out = run(BRUTE, path=path, timeout=30)
        if status == "ok":
            verdict = ("correct" if out == expected else "WRONG") + (", TLE" if secs > LIMIT else "")
        else:
            verdict = "%s (%s)" % (status, out)
        print("    %-34s n = %6d   %6.2f s   %s" % (name, n, secs, verdict))


if __name__ == "__main__":
    main()