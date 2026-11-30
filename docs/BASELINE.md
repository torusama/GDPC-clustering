# Baseline trước triển khai

Ngày kiểm tra: 30/11/2026.

- Môi trường: `.venv`, CPython 3.12.16.
- Cài đặt: `uv pip install --python .venv/bin/python -r requirements.txt -e .`.
- Kiểm tra: `.venv/bin/python -m pytest tests/test_base.py -q`.
- Kết quả: **11 passed**, 1.29 giây. Đây chỉ là smoke test BASE.
- Kiểm tra phụ thuộc DPC trên hai mẫu: `NotImplementedError: TASK 04: implement DPC.fit.`
- DPC thuộc An theo phân công; chưa thể chạy đầy đủ các thực nghiệm so sánh.
