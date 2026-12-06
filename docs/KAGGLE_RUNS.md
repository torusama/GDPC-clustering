# Chạy CPU trên Kaggle — 04/12/2026

Kaggle là môi trường tính toán cho các lượt 03/04 đã lưu. TA sau đó xác nhận Google Colab thay cho Molab; các notebook công khai sẽ dùng Colab, còn W&B offline trong job được giữ để đồng bộ sau. Các job Kaggle dưới đây private; không đưa credential vào source hoặc dataset.

## Các job

| Job | Link | Phạm vi |
| --- | --- | --- |
| Kiểm tra Linux | [smoke](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-smoke) | Xác minh dữ liệu, kiểm thử và hàm tác giả trên Zoo |
| Pendigits tác giả | [pendigits](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-pendigits) | Hàm gốc + adapter I/O; budget 4 giờ |
| Letter tác giả | [letter](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-letter) | Hàm gốc + adapter I/O; budget 8 giờ |
| Ablation | [03](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-03) | 10 cấu hình; xuất session Marimo và HTML từ phép đo |
| Iris | [04](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-04) | 4 thuật toán; xuất session Marimo và HTML từ phép đo |
| Machine PRP | [Machine](https://www.kaggle.com/code/vtan2405/gdpc-machine-prp-20261205-run) | Hoàn tất 10 lượt 6d/7d; giả thuyết nhãn chưa xác nhận theo paper |

Trạng thái thực tế phải xem bằng CLI hoặc `results/kaggle/launch_status.json`; có metadata không đồng nghĩa đã chạy xong. Các lượt dài chỉ được gửi sau khi smoke đạt.

## Thiết kế và provenance

- Snapshot lấy từ working tree hiện tại, gồm cả code chưa commit. `bundle-manifest.json` ghi hash từng file, HEAD nền và URL hàm tác giả gốc. Không clone branch cũ thay cho source hiện hành.
- Chỉ đóng gói code Python, configs, notebook 03/04, raw Zoo/Pendigits/Letter cùng metadata, hàm gốc và perpy 0.1.14. Không đóng gói môi trường ảo hoặc `.env`.
- Dataset private: [gdpc-cpu-20261204](https://www.kaggle.com/datasets/vtan2405/gdpc-cpu-20261204). Giữ quyền của tác giả gốc; không cấp lại license cho code/dữ liệu bên thứ ba.
- File payload dùng đuôi `.bin` để Kaggle không tự giải nén; nội dung là ZIP có SHA-256. Bootstrap kiểm tra hash trước khi giải nén vào `/tmp`.
- Venv và source làm việc nằm trong `/tmp`; output ở `/kaggle/working`, gồm source snapshot, job context, package versions, CSV/nhãn/log và W&B offline. Tránh xuất cả venv thành output.
- Phiên bản thư viện trực tiếp được cố định theo môi trường local. Python/OS/CPU vẫn có thể khác và được ghi lại. Thread BLAS/OpenMP đặt bằng 1. Không gộp runtime Kaggle vào batch tốc độ Windows hoặc kết luận tỷ lệ nhanh hơn trên cùng phần cứng.
- Dữ liệu thực phải khớp fingerprint local trước khi chạy. Với Two Moons sinh lại trên Linux, so nhãn chính xác và so ma trận với snapshot local ở sai số tuyệt đối tối đa `1e-14`; ghi fingerprint thực tế, fingerprint tham chiếu và sai khác lớn nhất. Cả năm tỷ lệ vẫn dùng cùng một X trong lượt ablation. Không dùng GPU vì các implementation hiện tại chạy trên CPU.
- Adapter tác giả nhận `--interpreter` là Python Linux của venv, không dùng đường dẫn `Scripts/python.exe` Windows. Không thay grouping/density/clustering gốc.
- perpy được cài nguyên archive với `--no-deps` sau scikit-learn đã pin; tránh phụ thuộc distribution `sklearn` cũ, không sửa source perpy.

## Theo dõi và lấy kết quả

Collector kiểm tra trạng thái, tải job đã xong và nhập JSON tác giả sau khi xác minh bundle/dữ liệu/metric; không ghi đè kết quả khác đã có:

```powershell
& tmp/task04-env/Scripts/python.exe -X utf8 -m benchmarks.collect_kaggle
# Giữ tiến trình theo dõi tự tải khi các job xong:
& tmp/task04-env/Scripts/python.exe -X utf8 -m benchmarks.collect_kaggle --watch
```

Đóng máy không ảnh hưởng phép tính Kaggle. Collector local cần chạy lại khi mở máy nếu đã bị ngắt. Sau khi hai JSON tác giả đã được nhập, collector gọi finalizer để tạo review riêng tại `results/experiment01_review/task06-kaggle-20261204-final/`. Chỉ tạo một lần; không ghi đè review đã có. Có thể chạy finalizer thủ công theo [REMAINING_WORK.md](REMAINING_WORK.md) với thư mục đầu ra mới nếu cần.

```powershell
kaggle kernels status vtan2405/gdpc-cpu-20261204-pendigits
kaggle kernels logs vtan2405/gdpc-cpu-20261204-pendigits
kaggle kernels status vtan2405/gdpc-cpu-20261204-letter
kaggle kernels logs vtan2405/gdpc-cpu-20261204-letter
```

Khi một job hoàn tất, tải vào thư mục mới để giữ lịch sử:

```powershell
kaggle kernels output vtan2405/gdpc-cpu-20261204-pendigits -p results/kaggle/pendigits-v1
kaggle kernels output vtan2405/gdpc-cpu-20261204-letter -p results/kaggle/letter-v1
kaggle kernels output vtan2405/gdpc-cpu-20261204-03 -p results/kaggle/03-v1
kaggle kernels output vtan2405/gdpc-cpu-20261204-04 -p results/kaggle/04-v1
```

Kiểm tra `bootstrap_status.json`, `results/job.json`, fingerprint/hash nguồn và trạng thái kết quả trước khi ghép. Trạng thái Kaggle complete chỉ xác nhận script kết thúc; tác giả vẫn có thể đạt giới hạn timeout, được ghi riêng ở `author_status` và JSON của dataset.

Các file tác giả nằm ở `results/authors/<dataset>.json` bên trong output tải về. Khi nhập vào review phải giữ nguyên JSON và lưu provenance Kaggle bên cạnh; không thay các kết quả cũ đã có. Các file 03/04 ở `results/experiment/`, cùng HTML và session notebook tại `results/`.

## Tạo snapshot mới

```powershell
& tmp/task04-env/Scripts/python.exe -X utf8 -m benchmarks.prepare_kaggle --destination tmp/kaggle-new-snapshot --owner vtan2405 --slug gdpc-cpu-new-snapshot
```

Builder chỉ tạo file local. Để upload trên Windows, chuyển thư mục làm việc đến `dataset/` rồi gọi `kaggle datasets create -p . --keep-tabular`; tránh lỗi cache upload của CLI khi đưa đường dẫn nhiều cấp. Với dataset đã có, dùng `datasets version -p . -m "..."`. Sau đó chuyển đến thư mục job và gọi `kaggle kernels push -p . --timeout <seconds>`. Chọn timeout của kernel lớn hơn budget worker để còn thời gian cài môi trường và lưu output.
