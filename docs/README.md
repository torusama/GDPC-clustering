# Tài liệu dự án

| Tài liệu | Nội dung |
| --- | --- |
| [Cài đặt và chạy](getting-started.md) | Môi trường, Google Colab, batch và tracking |
| [Kiến trúc](architecture.md) | Luồng xử lý, cấu trúc thư mục và giao diện chung |
| [Hướng dẫn phát triển](BASE.md) | Hợp đồng dữ liệu/thuật toán, cấu hình và quy ước mã nguồn |
| [Kế hoạch dự án](project-plan.md) | Phân rã 10 task, dataset, đầu ra và thứ tự phụ thuộc |
| [Việc còn lại](REMAINING_WORK.md) | Review 7 dataset tác giả, thiết kế 03/04 và lệnh chạy sau |
| [Kết quả 03/04](EXPERIMENT03_04.md) | 10 cấu hình ablation, 4 thuật toán Iris, CSV/hình/session và phân tích |
| [Chạy trên Kaggle](KAGGLE_RUNS.md) | Job CPU private, provenance, trạng thái và lệnh tải kết quả |
| [Chỉ mục thực nghiệm](experiments.md) | Notebook, trạng thái, đầu ra và liên kết Colab/W&B |
| [Experiment 01](EXPERIMENT01.md) | 36 lượt đạt, bảng ba nguồn, nhãn và giới hạn Machine |
| [Experiment 02](EXPERIMENT02.md) | Phép đo Colab, môi trường, CSV và giới hạn so sánh |
| [Điều tra Task 06](TASK06_INVESTIGATION.md) | Nguồn UCI, Ecoli/Segment/Pendigits/Letter, perpy, code tác giả và giới hạn |
| [Tái dựng Machine](MACHINE_RECONSTRUCTION.md) | Tám khoảng PRP có sẵn từ UCI; nhánh 7d/6d đã chạy, không xác nhận nhãn paper |
| [Review timeout Task 06](TASK06_TIMEOUT_REVIEW.md) | Budget theo dataset, log CPU/RAM, tái sử dụng kết quả và phân biệt bằng chứng/giả thuyết |
| [Giao thức thực nghiệm](experimental_protocol.md) | Tham số, diễn giải thuật toán, độ đo và phạm vi đo |
| [Thuật toán DPC](DPC.md) | Công thức, ví dụ tính tay, quy tắc hòa, hai chế độ khoảng cách và benchmark |
| [Bàn giao Task 04](TASK04_REPORT.md) | Chín yêu cầu DPC, kiểm thử, số liệu smoke và giới hạn |
| [Kết quả và giới hạn](EXPERIMENT_RESULTS.md) | Số liệu đã chạy và các giới hạn tái hiện |
| [Bàn giao](HANDOFF.md) | Artifacts, cách tái lập và phần còn thiếu |
| [Kiểm thử nền tảng](BASELINE.md) | Kết quả kiểm tra BASE trước khi triển khai |
| [Tài liệu tham khảo](references.md) | Bài báo và tài liệu công cụ |
| [Đề bài](assignment.md) | Yêu cầu học thuật, báo cáo và nộp bài |

Nguồn dữ liệu và quy trình chuẩn bị được quản lý tại [data/README.md](../data/README.md). Báo cáo được build trên Overleaf; nguồn LaTeX trong `report/` được quản lý riêng và không commit. [Report.pdf](../Report.pdf) hiện là bản thảo.

## Yêu cầu học thuật

Tự cài đặt GDPC từ mô tả bài báo; mã tác giả chỉ phục vụ đối chiếu. Báo cáo theo định dạng IEEE conference, 10–15 trang nội dung, có bài báo gốc và ít nhất năm tài liệu liên quan. Hình/bảng do nhóm tạo, có caption và tham chiếu; mọi công thức giải thích ký hiệu. Xem [đề bài đầy đủ](assignment.md) để kiểm tra tiêu chí và trọng số chấm điểm.

Repository dùng làm chỉ mục nộp bài: cần thông tin thành viên/phân công, PDF gốc, báo cáo ở root và các liên kết Colab/W&B đã xác minh. Các vấn đề dữ liệu chưa xác minh và các đầu ra còn thiếu phải được giữ rõ trong kết quả và báo cáo.
