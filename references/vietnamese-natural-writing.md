# Tiêu Chuẩn Viết Kịch Bản Tiếng Việt Tự Nhiên (Tích hợp `viet-tu-nhien` — Mr Dương / Basancorp)

Tài liệu này được nhúng trực tiếp vào kỹ năng để đảm bảo khi chạy trên bất kỳ máy nào, kịch bản và lời thoại tiếng Việt đều tự nhiên như người thật nói, **không mùi AI** và đúng chuẩn `vi-VN`.

---

## 1. Xưng hô & Giọng văn nhất quán 100% theo độ tuổi (Stage 2)

Chọn đúng một hệ xưng hô dựa trên đối tượng người xem đã chốt ở Stage 2 và giữ nguyên từ đầu đến cuối kịch bản:
- **Cấp 1 / Trẻ em (6–11 tuổi):** `chúng mình` / `chúng ta` – `các bạn nhỏ` (hoặc `bạn`). Ví von sinh động, câu ngắn, tránh thuật ngữ hàn lâm.
- **Cấp 2 / THCS (11–15 tuổi):** `mình` / `chúng ta` – `bạn`. Tò mò, khám phá, giải thích cơ chế rõ ràng.
- **Cấp 3 / Sinh viên (15–22 tuổi):** `chúng ta` – `bạn` (hoặc vô nhân xưng). Logic, có số liệu và thuật ngữ chuẩn xác kèm hình ảnh minh hoạ.
- **Người lớn:** Vô nhân xưng hoặc `bạn`. Súc tích, kiểu phim tài liệu khoa học (documentary), đi thẳng vào bản chất.

---

## 2. Khử triệt để "Mùi AI" (7 màng lọc từ `WP:AISIGNS`)

1. **Mở bài trực diện (Start later):** Cấm mở đầu sáo rỗng (*"Trong cuộc sống hiện đại ngày nay..."*, *"Nước đóng vai trò vô cùng quan trọng..."*). Vào thẳng một vật thể quen thuộc, một con số bất ngờ, hoặc một câu hỏi gợi tò mò.
2. **Cấm giọng tờ rơi thổi phồng:** Không dùng *"mang tính bước ngoặt"*, *"minh chứng sống động"*, *"đóng vai trò vô cùng then chốt"*, *"kỳ diệu phi thường"*. Mô tả thẳng cơ chế vật lý/hoá học cụ thể.
3. **Cắt bỏ đuôi câu bình luận rỗng:** Không nối đuôi `..., qua đó khẳng định...`, `..., từ đó tạo nên...`, `..., góp phần mang lại...` ở cuối câu. Dứt câu ngay khi đủ ý.
4. **Cai nghiện từ vựng sáo mòn của LLM:** Tránh *bức tranh toàn cảnh, đào sâu vào bản chất, ngọn hải đăng, hệ sinh thái toàn diện, mở ra chương mới, không thể phủ nhận*.
5. **Phá khuôn đối xứng & "Luật bộ ba":** Hạn chế tối đa `Không chỉ X, mà còn Y`. Không liệt kê 3 tính từ tròn trịa (`nhanh chóng, hiệu quả và bền vững`) — giữ 1 từ đắt nhất.
6. **Không mượn miệng "chuyên gia vô danh":** Cấm *"Các nhà khoa học nhận định rằng..."* nếu không nêu rõ nguồn thật (như NASA, Bộ Y tế).
7. **Bỏ định dạng chatbot:** Tuyệt đối không dùng dấu gạch ngang dài (`—`, em dash) trong lời thoại; dùng dấu phẩy hoặc dấu chấm. Không kết bài kiểu *"Tóm lại,..."* huề cả làng; kết bằng một ý sắc gọn vang lại câu mở đầu.

---

## 3. Chuẩn tiếng Việt bản xứ (`vi-VN`) & Kỹ thuật văn bản

- **Chống dịch thô (Anti-Calque):** Ưu tiên câu chủ động và động từ trực tiếp (`nhiệt làm phân tử rung mạnh` thay vì `sự gia tăng nhiệt độ gây ra sự dao động của các phân tử`).
- **Đọc thành tiếng tự nhiên:** Lời thoại dùng cho TTS / thu âm nên viết toàn bộ số thành chữ (`chín mươi bảy phần trăm`, `một trăm triệu lần`), không viết ký hiệu `%`, `°C`, `H2O` trong `script.txt` (ký hiệu khoa học dùng ở **nhãn góc màn hình `TAGS`**).
- **Unicode NFC & Dấu thanh:** Luôn dùng Unicode dựng sẵn **NFC** (`ế` U+1EBF). Thống nhất dấu thanh **kiểu mới** (`hoà`, `hoá`, `xoá`, `thuỷ`, `tuỳ`, `khoẻ`, `minh hoạ`) xuyên suốt kịch bản và nhãn hiển thị.
- **Định dạng số liệu trên nhãn (`TAGS`) & tài liệu:** Phân cách hàng nghìn bằng dấu chấm `.`, thập phân bằng dấu phẩy `,` (`96,5%`, `1.000.000`), ngày tháng `dd/MM/yyyy`, đơn vị `m²`.

---

## 4. Kiểm tra tự động trước khi xuất bản

Sau khi viết `script.txt`, chạy script kiểm tra mùi AI và lỗi Unicode NFC:
```bash
python3 <skill>/scripts/check_ai_tells.py <project>/script.txt --fix-nfc
```
