import Session3.Btap.Bai7.doi_soat as doi_soat


def show_menu():
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def show_summary(system_book, bank_book):
    count, total = doi_soat.summarize(system_book)
    print("Hệ thống: %d giao dịch, tổng %s" % (
        count, doi_soat.format_money(total)))
    count, total = doi_soat.summarize(bank_book)
    print("Ngân hàng: %d giao dịch, tổng %s" % (
        count, doi_soat.format_money(total)))


def add_transaction(system_book, bank_book):
    print("1. Sổ hệ thống  2. Sổ ngân hàng")
    choice = input("Chọn sổ: ").strip()
    if choice == "1":
        book = system_book
    elif choice == "2":
        book = bank_book
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code = input("Nhập mã giao dịch: ").strip()
    amount_text = input("Nhập số tiền: ").strip()
    try:
        amount = int(amount_text)
    except ValueError:
        amount = 0

    success, message = doi_soat.add_tx(book, code, amount)
    print(message)


def join_codes(codes):
    if not codes:
        return "(không có)"
    return ", ".join(codes)


def reconcile(system_book, bank_book):
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice == "1":
        result = doi_soat.reconcile_v1(system_book, bank_book)
    elif choice == "2":
        result = doi_soat.reconcile_v2(system_book, bank_book)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    only_system, only_bank, different = result
    print("Chỉ có ở hệ thống: " + join_codes(only_system))
    print("Chỉ có ở ngân hàng: " + join_codes(only_bank))

    if not different:
        print("Lệch số tiền: (không có)")
        return

    lines = []
    for code, system_amount, bank_amount in different:
        lines.append(
            "%s hệ thống %s, ngân hàng %s" % ( code, doi_soat.format_money(system_amount), doi_soat.format_money(bank_amount),))
    print("Lệch số tiền: " + "; ".join(lines))


def run_benchmark():
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    previous_v1 = None
    previous_v2 = None

    for n, time_v1, time_v2 in doi_soat.benchmark():
        if previous_v1 is None:
            print("%d | %.1f | %.1f" % (n, time_v1, time_v2))
        else:
            print("%d | %.1f (x%.1f) | %.1f (x%.1f)" % (n, time_v1, time_v1 / previous_v1, time_v2, time_v2 / previous_v2,))
        previous_v1 = time_v1
        previous_v2 = time_v2


def main():
    system_book, bank_book = doi_soat.make_books()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            choice = "5"

        if choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        elif choice == "1":
            show_summary(system_book, bank_book)
        elif choice == "2":
            add_transaction(system_book, bank_book)
        elif choice == "3":
            reconcile(system_book, bank_book)
        elif choice == "4":
            run_benchmark()
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        print()


if __name__ == "__main__":
    main()