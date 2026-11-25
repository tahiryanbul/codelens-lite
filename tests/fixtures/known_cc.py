"""UC-03 test fixture'ı: CC değerleri elle hesaplanmış fonksiyonlar.

Bu dosya yalnızca analiz edilir, asla çalıştırılmaz.
Elle hesap: CC = karar noktası sayısı + 1.
Karar noktaları: if, elif, for, while, except, and, or, ternary (x if c else y).
"""


def cc01_straight(a, b):
    # karar noktası yok -> CC 1
    return a + b


def cc02_single_if(x):
    # if -> CC 2
    if x > 0:
        return "pozitif"
    return "pozitif değil"


def cc02_ternary(a, b, flag):
    # ternary -> CC 2
    return a if flag else b


def cc03_if_elif(x):
    # if + elif -> CC 3 (else sayılmaz)
    if x > 0:
        return 1
    elif x < 0:
        return -1
    else:
        return 0


def cc03_while(n):
    # while + if -> CC 3
    total = 0
    while n > 0:
        if n % 2 == 0:
            total += n
        n -= 1
    return total


def cc04_loop_if_and(items):
    # for + if + and -> CC 4 (and da karar noktası)
    count = 0
    for x in items:
        if x > 0 and x < 10:
            count += 1
    return count


def cc04_try_except(text):
    # except + except + if -> CC 4
    try:
        value = int(text)
    except ValueError:
        return None
    except TypeError:
        return None
    if value < 0:
        return 0
    return value


class Grader:
    def grade(self, score):
        # if + elif + elif -> CC 4, Radon adı: Grader.grade
        if score >= 90:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 50:
            return "C"
        return "F"


def cc10_boundary(code):
    # if + 8 elif = 9 karar noktası -> CC 10 (vurgulanMAMALI)
    if code == 1:
        return "a"
    elif code == 2:
        return "b"
    elif code == 3:
        return "c"
    elif code == 4:
        return "d"
    elif code == 5:
        return "e"
    elif code == 6:
        return "f"
    elif code == 7:
        return "g"
    elif code == 8:
        return "h"
    elif code == 9:
        return "i"
    return "?"


def cc11_boundary(code):
    # if + 9 elif = 10 karar noktası -> CC 11 (vurgulanMALI)
    if code == 1:
        return "a"
    elif code == 2:
        return "b"
    elif code == 3:
        return "c"
    elif code == 4:
        return "d"
    elif code == 5:
        return "e"
    elif code == 6:
        return "f"
    elif code == 7:
        return "g"
    elif code == 8:
        return "h"
    elif code == 9:
        return "i"
    elif code == 10:
        return "j"
    return "?"