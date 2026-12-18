# Kênh hoạt hình "Count with Pip": hướng dẫn tiếp tục làm việc

## 1. Tình trạng hiện tại (18/12/2026)

| Hạng mục | Tình trạng |
|---|---|
| Tập 01: Đếm bóng bay 1–5 | Đã dựng xong (`EP01/`) |
| Tập 02: Pip ở nông trại | Đã dựng xong (`EP02/`) |
| Tập 03: Pip tìm màu sắc | Đã dựng xong (`EP03/`) |
| Kế hoạch kênh | `KE HOACH KENH HOAT HINH PIP.md` |
| Lịch đăng tuần 1 + hướng dẫn hẹn giờ YouTube Studio | `LICH DANG TUAN 1.md` |
| Việc tiếp theo (đề xuất) | Video sinh nhật mẫu có tên bé; gói video tuần 2 |

## 2. Cấu trúc mã

| Tệp | Vai trò |
|---|---|
| `pip_common.py` | Phần dùng chung: vẽ nền, nhân vật Pip, khung phụ đề, nhạc nền, hiệu ứng âm thanh, giọng đọc, xuất video |
| `render_pip_ep01.py` | Tập 01 (mã độc lập, viết trước khi tách `pip_common.py`) |
| `render_pip_ep02.py`, `render_pip_ep03.py` | Tập 02, 03 (dùng `pip_common.py`) |
| `fonts/Fredoka.ttf` | Phông chữ (giấy phép SIL OFL, xem `fonts/OFL.txt`) |

Muốn làm tập mới: sao chép `render_pip_ep03.py`, rồi sửa danh sách nội dung, hàm `frame(t)` và `VOICE`.

## 3. Chạy lại trên máy khác

Cần cài: Python 3, `pip install pillow numpy`, `ffmpeg`, `espeak-ng`.

Trên Windows, cài ffmpeg và espeak-ng rồi thêm thư mục của chúng vào biến PATH.

Chạy trong thư mục `kenh-hoat-hinh`:

```bash
python3 render_pip_ep02.py fonts/Fredoka.ttf EP02            # dựng video đầy đủ (khoảng 3 phút)
python3 render_pip_ep02.py fonts/Fredoka.ttf preview preview  # chỉ xuất ảnh xem trước
```

## 4. Tiếp tục với Claude

- **Cách 1, nên dùng:** mở lại đúng phiên Claude Code này trên claude.ai/code (hoặc ứng dụng Claude) ở máy cơ quan. Toàn bộ hội thoại vẫn còn.
- **Cách 2:** mở phiên mới với kho `hieu102`, nhánh `claude/kind-bohr-f0fjgl`, rồi yêu cầu Claude đọc tệp này.
