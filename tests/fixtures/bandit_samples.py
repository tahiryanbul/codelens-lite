"""UC-04 test fixture'ı: Bandit'in yakalaması beklenen bilinen sorunlar.

Bu dosya yalnızca analiz edilir, asla çalıştırılmaz.
Beklenen (Bandit 1.9.4): B404 (LOW), B602 (HIGH), B307 (MEDIUM), B101 (LOW).
Toplam 1 High, 1 Medium, 2 Low -> güvenlik cezası 20 + 8 + 4 = 32, skor 68.
"""

import subprocess  # B404: subprocess import -> LOW


def run_shell(cmd):
    # B602: shell=True ile subprocess -> HIGH
    return subprocess.call(cmd, shell=True)


def calc(expr):
    # B307: eval kullanımı -> MEDIUM
    return eval(expr)


def check_positive(x):
    # B101: assert kullanımı -> LOW
    assert x > 0
    return x