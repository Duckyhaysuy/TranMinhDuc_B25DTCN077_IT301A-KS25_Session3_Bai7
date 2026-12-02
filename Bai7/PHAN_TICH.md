# PHÂN TÍCH & THIẾT KẾ – VNPAY Reconciliation CLI

## 1. Bài toán (nói ngắn gọn)
Có hai sổ: **hệ thống** và **ngân hàng**. Mỗi giao dịch là `[mã, số tiền]`. Cần tìm 3 nhóm:
1. Chỉ có ở hệ thống
2. Chỉ có ở ngân hàng
3. Có ở cả hai nhưng **lệch số tiền**

Ràng buộc: không dùng `dict`, `set`, `collections`; không làm đổi hai sổ.

## 2. Input / Output từng chức năng

| Chức năng | Input | Output (trường hợp thường) | Trường hợp bẫy |
|---|---|---|---|
| 1. Tóm tắt | không | 2 dòng: `Hệ thống: 5 giao dịch, tổng 4.299.000đ` / `Ngân hàng: ...` | Sổ rỗng → `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | chọn sổ (1/2), mã, số tiền | `Đã thêm giao dịch.` | Chọn sổ sai → `Lựa chọn không hợp lệ.`; mã sai dạng → `Mã giao dịch không hợp lệ.`; mã trùng → `Mã giao dịch đã tồn tại.`; tiền không phải số nguyên dương (chữ, 0, âm, số thập phân) → `Số tiền phải là số nguyên dương.` |
| 3. Đối soát | chọn giải pháp (1/2) | 3 dòng, mã tăng dần | Chọn sai → `Lựa chọn không hợp lệ.`; nhóm rỗng → `(không có)`; một/hai sổ rỗng → mọi giao dịch của sổ còn lại vào nhóm "chỉ có ở"; hai sổ khác thứ tự vẫn đúng; sổ không bị đổi |
| 4. Đo so sánh | không | Bảng thời gian n = 1000, 2000, 4000 và tỉ lệ so với dòng trước | – |
| 5. Thoát | không | `Đã lưu biên bản đối soát. Tạm biệt!` | – |
| Menu chính | số 1–5 | chạy chức năng | Nhập sai (chữ, rỗng, 0, 6...) → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu |

> Các thông báo lỗi của `add_tx` mình tự đặt (xem docstring trong `doi_soat.py`). Nếu đề/kiem_tra.py của bạn quy định chữ khác thì sửa 3 chuỗi đó cho khớp.

## 3. Luồng chương trình
```
tạo 2 sổ mẫu bằng make_books()
lặp mãi:
    in menu chính
    đọc lựa chọn
    nếu là 5  -> in lời chào, thoát vòng lặp
    nếu là 1  -> in tóm tắt
    nếu là 2  -> chọn sổ -> nhập mã, tiền -> add_tx -> in thông báo
    nếu là 3  -> chọn giải pháp -> chạy reconcile_v1/v2 -> in 3 dòng
    nếu là 4  -> benchmark -> in bảng
    ngược lại -> in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    (mọi lỗi bất ngờ đều được bắt, chương trình không bị dừng)
```

## 4. Hai giải pháp đối soát

Dữ liệu mẫu:

| Hệ thống | Ngân hàng |
|---|---|
| VP1003: 89.000 | VP1006: 800.000 |
| VP1001: 1.500.000 | VP1004: 185.000 |
| VP1005: 700.000 | VP1002: 1.210.000 |
| VP1006: 800.000 | VP1003: 98.000 |
| VP1002: 1.210.000 | VP1001: 1.500.000 |

Kết quả đúng: chỉ hệ thống = `VP1005`; chỉ ngân hàng = `VP1004`; lệch = `VP1003 (89.000 vs 98.000)`.

### Giải pháp 1 – Dò từng giao dịch (vét cạn)
**Ý tưởng:** với mỗi giao dịch của hệ thống, quét cả sổ ngân hàng để tìm mã trùng; rồi làm ngược lại để tìm giao dịch chỉ có ở ngân hàng.

**Minh họa:** VP1003 (hệ thống) → quét sổ ngân hàng: gặp VP1003 ở vị trí 4, tiền khác → lệch. VP1005 → quét hết 5 dòng không thấy → "chỉ có ở hệ thống". VP1004 (ngân hàng) → quét sổ hệ thống không thấy → "chỉ có ở ngân hàng".

**Mã giả:**
```
với mỗi tx trong sổ_hệ_thống:
    tìm tx2 trong sổ_ngân_hàng có cùng mã
    nếu không thấy: thêm vào chỉ_hệ_thống
    nếu thấy mà tiền khác: thêm vào lệch
với mỗi tx2 trong sổ_ngân_hàng:
    nếu không có mã nào ở sổ_hệ_thống: thêm vào chỉ_ngân_hàng
sắp xếp 3 nhóm theo mã
```

### Giải pháp 2 – Sắp xếp rồi duyệt hai con trỏ (merge)
**Ý tưởng:** sắp xếp **bản sao** của hai sổ theo mã, rồi đi song song bằng hai con trỏ `i`, `j`; mã nhỏ hơn chắc chắn không có ở bên kia.

**Minh họa (sau khi sắp xếp):**
```
HT: 1001 1002 1003 1005 1006
NH: 1001 1002 1003 1004 1006
 i=1001,j=1001 -> bằng, tiền bằng  -> i++, j++
 1002 vs 1002 -> bằng, tiền bằng   -> i++, j++
 1003 vs 1003 -> bằng, tiền khác   -> LỆCH, i++, j++
 1005 vs 1004 -> 1004 nhỏ hơn      -> chỉ ngân hàng, j++
 1005 vs 1006 -> 1005 nhỏ hơn      -> chỉ hệ thống,  i++
 1006 vs 1006 -> bằng, tiền bằng   -> xong
```

**Mã giả:**
```
a = sorted(sổ_hệ_thống theo mã)   # bản sao, sổ gốc giữ nguyên
b = sorted(sổ_ngân_hàng theo mã)
i = 0, j = 0
khi i < len(a) và j < len(b):
    nếu mã a[i] == mã b[j]: nếu tiền khác -> lệch; i++, j++
    nếu mã a[i] <  mã b[j]: chỉ_hệ_thống += a[i]; i++
    ngược lại:              chỉ_ngân_hàng += b[j]; j++
phần còn dư của a -> chỉ_hệ_thống; phần còn dư của b -> chỉ_ngân_hàng
```

**Lưu ý:** mã được so theo `(độ dài, chuỗi)` để `VP999999` đứng sau `VP1000` đúng thứ tự số. Dùng `sorted()` (không phải `.sort()`) nên không làm đổi sổ gốc (Bẫy 4).

## 5. So sánh

(n = số giao dịch mỗi sổ)

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O) | O(n²) | O(n log n) |
| Bộ nhớ phụ | O(1) (ngoài kết quả) | O(n) (hai bản sao đã sắp xếp) |
| Độ dễ đọc | Rất dễ hiểu, hai vòng lặp | Cần hiểu kỹ thuật hai con trỏ |
| Dễ bảo trì | Ít code, ít lỗi | Nhiều nhánh hơn, dễ sai biên |
| Phù hợp ngày sale (≥100.000) | Không – quá chậm | Có |

**Số đo trên máy của mình** (chức năng 4, timeit, lấy lần nhanh nhất):

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1000 | 33.8 | 0.8 |
| 2000 | 139.3 (x4.1) | 2.0 (x2.4) |
| 4000 | 572.1 (x4.1) | 4.2 (x2.1) |

- n gấp đôi → giải pháp 1 chậm **~4 lần** (đúng O(n²)); giải pháp 2 chỉ chậm **~2 lần** (đúng O(n log n), gần tuyến tính).
- Với n = 100.000, giải pháp 2 chạy khoảng **0,19 giây** (yêu cầu ≤ 2 giây). Giải pháp 1 ở mức đó ước tính cỡ 100.000² / 4000² × 572 ms ≈ **vài phút** (suy ra từ quy luật O(n²), không chạy thật).

## 6. Chọn giải pháp cho ngày sale
**Chọn giải pháp 2.** Ngày sale có hơn 100.000 giao dịch; giải pháp 1 phải làm cỡ 10 tỉ phép so sánh nên không kịp giờ chốt sổ, còn giải pháp 2 chỉ mất khoảng 0,2 giây. Cái giá phải trả là thêm O(n) bộ nhớ cho hai bản sao – không đáng kể so với lợi ích về tốc độ. Giải pháp 1 vẫn dùng được cho sổ nhỏ (vài trăm giao dịch) vì dễ đọc và dễ kiểm tra, và có thể dùng để đối chiếu kết quả của giải pháp 2.
