import random
import timeit


def make_books():
    system_book = [
        ["VP1003", 89000],
        ["VP1001", 1500000],
        ["VP1005", 700000],
        ["VP1006", 800000],
        ["VP1002", 1210000],
    ]
    bank_book = [
        ["VP1006", 800000],
        ["VP1004", 185000],
        ["VP1002", 1210000],
        ["VP1003", 98000],
        ["VP1001", 1500000],
    ]
    return system_book, bank_book


def make_big_books(n):
    rng = random.Random(2024)
    system_book = [
        ["VP%d" % (1000 + i), 10000 * (1 + i % 90)]
        for i in range(n)
    ]
    bank_book = [list(tx) for tx in system_book]

    for i in range(0, n, 10):
        bank_book[i][1] += 1000

    bank_book = [tx for i, tx in enumerate(bank_book) if i % 17 != 0]
    for k in range(n // 20):
        bank_book.append(["VP%d" % (1000 + n + k), 50000])

    rng.shuffle(system_book)
    rng.shuffle(bank_book)
    return system_book, bank_book


def format_money(amount):
    return "{:,}".format(amount).replace(",", ".") + "đ"


def summarize(book):
    total = 0
    for tx in book:
        total += tx[1]
    return len(book), total


def code_key(code):
    return len(code), code


def add_tx(book, code, amount):

    digits = code[2:]
    if len(code) < 6 or code[:2] != "VP" or not digits.isdigit():
        return False, "Mã giao dịch không hợp lệ."

    for tx in book:
        if tx[0] == code:
            return False, "Mã giao dịch đã tồn tại."

    if type(amount) != int or amount <= 0:
        return False, "Số tiền phải là số nguyên dương."

    book.append([code, amount])
    return True, "Đã thêm giao dịch."


def reconcile_v1(system_book, bank_book):
    only_system = []
    only_bank = []
    different = []

    for sys_tx in system_book:
        bank_tx_found = None
        for bank_tx in bank_book:
            if bank_tx[0] == sys_tx[0]:
                bank_tx_found = bank_tx
                break

        if bank_tx_found is None:
            only_system.append(sys_tx[0])
        elif sys_tx[1] != bank_tx_found[1]:
            different.append([sys_tx[0], sys_tx[1], bank_tx_found[1]])

    for bank_tx in bank_book:
        found = False
        for sys_tx in system_book:
            if sys_tx[0] == bank_tx[0]:
                found = True
                break
        if not found:
            only_bank.append(bank_tx[0])

    only_system.sort(key=code_key)
    only_bank.sort(key=code_key)
    different.sort(key=lambda tx: code_key(tx[0]))
    return only_system, only_bank, different


def reconcile_v2(system_book, bank_book):
    sys_sorted = sorted(system_book, key=lambda tx: code_key(tx[0]))
    bank_sorted = sorted(bank_book, key=lambda tx: code_key(tx[0]))

    only_system = []
    only_bank = []
    different = []
    i = 0
    j = 0

    while i < len(sys_sorted) and j < len(bank_sorted):
        sys_tx = sys_sorted[i]
        bank_tx = bank_sorted[j]
        sys_key = code_key(sys_tx[0])
        bank_key = code_key(bank_tx[0])

        if sys_key == bank_key:
            if sys_tx[1] != bank_tx[1]:
                different.append([sys_tx[0], sys_tx[1], bank_tx[1]])
            i += 1
            j += 1
        elif sys_key < bank_key:
            only_system.append(sys_tx[0])
            i += 1
        else:
            only_bank.append(bank_tx[0])
            j += 1

    while i < len(sys_sorted):
        only_system.append(sys_sorted[i][0])
        i += 1

    while j < len(bank_sorted):
        only_bank.append(bank_sorted[j][0])
        j += 1

    return only_system, only_bank, different


def benchmark(sizes=(1000, 2000, 4000)):
    rows = []
    for n in sizes:
        system_book, bank_book = make_big_books(n)
        time_v1 = timeit.timeit(lambda: reconcile_v1(system_book, bank_book),number=1,)
        time_v2 = timeit.timeit(lambda: reconcile_v2(system_book, bank_book), number=5,) / 5
        rows.append((n, time_v1 * 1000, time_v2 * 1000))
    return rows