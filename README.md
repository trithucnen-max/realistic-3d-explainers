# Realistic 3D Explainers — Phiên bản Basancorp

Kỹ năng tạo video giải thích khoa học & cơ chế hoạt động bằng đồ hoạ 3D chân thực (Three.js + Headless GPU Render + Lồng tiếng AI tự nhiên), phát triển và tuỳ biến bởi **Mr Dương - Basancorp**.

## Tính năng nổi bật

- **Quy trình khép kín:** Lên ý tưởng → Chọn thời lượng (20–60s), tỷ lệ (16:9 / 9:16) & **độ tuổi người nghe** (Cấp 1, Cấp 2, Cấp 3, Người lớn) → Viết kịch bản → Lồng tiếng → Render 1080p → Trộn âm thanh (-14 LUFS).
- **Tích hợp sẵn chuẩn Viết Tiếng Việt Tự Nhiên (`viet-tu-nhien`):**
  - Bộ 7 màng lọc khử "mùi AI" (`WP:AISIGNS`), chống dịch thô, giữ nhịp câu tự nhiên.
  - Xưng hô nhất quán 100% theo độ tuổi người xem.
  - Đảm bảo chuẩn Unicode **NFC**, dấu thanh **kiểu mới** (`hoà, thuỷ, hoá`), và công cụ kiểm tra tự động `scripts/check_ai_tells.py`.
- **Lồng tiếng thông minh:**
  - Mặc định dùng **VieNeu-TTS** cục bộ (giọng `"Hải Đăng"`, tốc độ `1.2x`).
  - Tự động dự phòng sang Edge Neural TTS (`free_voice.py`), ElevenLabs hoặc file tự thu âm khi chạy trên máy khác chưa cài VieNeu-TTS.

## Cài đặt trên máy mới

1. Sao chép thư mục này vào thư mục skills của agent (ví dụ `~/.gemini/config/skills/realistic-3d-explainers` hoặc `.agents/skills/realistic-3d-explainers`).
2. Cài đặt môi trường (Node 18+, Python 3.9+, FFmpeg, Chrome/Edge):
   - **macOS / Linux:**
     ```bash
     bash scripts/setup.sh
     ```
   - **Windows (PowerShell):**
     ```powershell
     powershell -ExecutionPolicy Bypass -File "scripts\setup.ps1"
     ```

## Cấu trúc thư mục

- `SKILL.md`: Hướng dẫn vận hành chính cho AI Agent.
- `references/`: Tài liệu hướng dẫn kịch bản, đối tượng người xem, chuẩn tiếng Việt tự nhiên (`vietnamese-natural-writing.md`), lồng tiếng, dựng cảnh 3D và kinh nghiệm xử lý lỗi.
- `engine/`: Bộ render GPU (`render.mjs`) và bộ trộn âm thanh/SFX/nhạc nền (`audio.mjs`).
- `scripts/`: Các công cụ hỗ trợ (`new_project.py`, `check_script.py`, `check_ai_tells.py`, `voice_in.py`, `free_voice.py`, `sheet.py`, `deliver.py`, `qa_review.py`).
- `templates/` & `examples/`: Mẫu khởi tạo `starter.html` và 2 dự án tham khảo (`microwave`, `wifi`).

## Tác giả & Bản quyền

- **Tác giả:** Mr Dương - Basancorp
- **Phiên bản:** `1.1.0`
- **Giấy phép:** MIT License
