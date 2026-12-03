# VNPAY Reconciliation CLI - Phân tích

# Hai cách đối soát

-Giải pháp 1:Với mỗi giao dịch trong sổ hệ thống, dò toàn bộ sổ ngân
  hàng; sau đó dò ngược để tìm giao dịch chỉ có ở ngân hàng. Cách này dễ theo
  dõi nhưng có độ phức tạp thời gian O(n * m), tương đương O(n²) khi hai sổ
  có kích thước gần bằng nhau.
-Giải pháp 2: Sắp xếp bản sao của mỗi sổ theo mã rồi dùng hai con trỏ
  duyệt đồng thời. Mã nhỏ hơn ở một phía không thể xuất hiện ở phần còn lại
  của phía kia. Thời gian là O(n log n + m log m), bộ nhớ phụ O(n + m).

Cả hai cách đều trả về ba danh sách: chỉ có ở hệ thống, chỉ có ở ngân hàng,
và lệch tiền (mỗi phần tử gồm mã, tiền hệ thống, tiền ngân hàng). Kết quả
được sắp theo mã; dùng `sorted()` trên bản sao nên không thay đổi hai sổ gốc.

# Đo thời gian

Chức năng 4 tạo dữ liệu bằng `make_big_books()` và đo bằng `timeit` với
n = 1.000, 2.000, 4.000. Thời gian phụ thuộc máy và phiên bản Python; bảng
trên màn hình in mili giây cùng tỉ lệ so với kích thước trước đó. Khi n tăng
gấp đôi, giải pháp 1 có xu hướng chậm khoảng bốn lần; giải pháp 2 tăng gần
hơn hai lần do chi phí sắp xếp.

Với 100.000 giao dịch, giải pháp 2 chỉ cần sắp xếp hai sổ và quét mỗi sổ
một lần, thay vì thực hiện hàng tỉ phép dò như giải pháp 1. Dùng chức năng 3
với lựa chọn 2 để đối soát dữ liệu lớn.