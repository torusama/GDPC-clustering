# Kế hoạch dự án

Đây là kế hoạch phân rã công việc ban đầu, không phải danh sách công việc đã hoàn tất. Trạng thái và giới hạn hiện tại được quản lý trong [HANDOFF.md](HANDOFF.md) và [EXPERIMENT_RESULTS.md](EXPERIMENT_RESULTS.md). Các đường dẫn mã nguồn bên dưới tính từ root repository.

### TASK 01 — Base: Thiết kế kiến trúc và khởi tạo dự án

- Thiết kế cấu trúc thư mục, giao diện thuật toán, luồng xử lý dữ liệu và hợp đồng đầu vào/đầu ra giữa các thành phần.
- Khởi tạo môi trường Python từ 3.9 trở lên; chọn phiên bản thư viện tương thích và cố định trong `requirements.txt`.
- Thiết lập cấu hình thực nghiệm, giá trị khởi tạo ngẫu nhiên, hệ thống ghi nhật ký, lưu kết quả, kiểm thử và tích hợp W&B.
- Quy định cách đặt tên bằng tiếng Anh, tài liệu mô tả hàm (docstring), cách quản lý mã nguồn và cách các thành viên phát triển song song.

**Đầu ra:** Bộ khung dự án, cấu hình, môi trường và tài liệu hướng dẫn phát triển.

### TASK 02 — Dataset: Thu thập và tiền xử lý dữ liệu

Chịu trách nhiệm chuẩn bị toàn bộ dữ liệu phục vụ bốn thực nghiệm. Các thông số bên dưới được ghi theo Bảng 5 của bài báo, không mặc định là thông số thực tế của mọi tệp tải về.

#### Dữ liệu thực tế — Thực nghiệm 1

1. **Zoo:** 101 mẫu, 16 đặc trưng, 7 lớp. Dữ liệu đặc điểm động vật. `dc = 0.718`.
   - Nguồn: https://archive.ics.uci.edu/dataset/111/zoo
2. **Thyroid (New Thyroid):** 215 mẫu, 5 đặc trưng, 3 lớp. Dữ liệu chức năng tuyến giáp. `dc = 0.045`.
   - Nguồn: https://archive.ics.uci.edu/dataset/102/thyroid+disease
3. **Ecoli:** 336 mẫu, 8 đặc trưng, 8 lớp theo bài báo. Dữ liệu vị trí protein. `dc = 0.093`.
   - Nguồn: https://archive.ics.uci.edu/dataset/39/ecoli
4. **Machine:** 209 mẫu, 7 đặc trưng, 8 lớp theo bài báo. Dữ liệu hiệu năng phần cứng. `dc = 0.106`.
   - Nguồn: https://archive.ics.uci.edu/dataset/29/computer+hardware
5. **Hayes-Roth:** 132 mẫu, 4 đặc trưng, 3 lớp. `dc = 0.166`.
   - Nguồn: https://archive.ics.uci.edu/dataset/44/hayes+roth
6. **Sobar-72:** 72 mẫu, 19 đặc trưng, 2 lớp. Dữ liệu hành vi liên quan nguy cơ ung thư cổ tử cung. `dc = 0.629`.
   - Nguồn: https://archive.ics.uci.edu/dataset/537/cervical+cancer+behavior+risk
7. **Segment:** 2.310 mẫu, 18 đặc trưng, 7 lớp theo bài báo. Dữ liệu đặc trưng vùng ảnh. `dc = 0.089`.
   - Nguồn: https://archive.ics.uci.edu/dataset/50/image+segmentation
8. **Pendigits:** 20.000 mẫu, 16 đặc trưng, 26 lớp theo bài báo (chưa khớp nguồn UCI). `dc = 0.150`.
   - Nguồn: https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits

#### Dữ liệu nhân tạo — Thực nghiệm 2 và 3

- **Two Moons:** tạo bằng `sklearn.datasets.make_moons`, gồm 2 đặc trưng, 2 cụm. Các kích thước dự kiến cho thực nghiệm tốc độ: 2.000, 4.000, 6.000, 8.000 và 10.000 mẫu.
- Nguồn/tài liệu: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html
- Cố định và ghi lại cấu hình tạo dữ liệu, mức nhiễu, thứ tự điểm và giá trị khởi tạo ngẫu nhiên; bài báo không nêu đầy đủ các thông số này.

#### Dữ liệu mới — Thực nghiệm 4

- **Iris:** 150 mẫu, 4 đặc trưng, 3 lớp. Có thể tải bằng `sklearn.datasets.load_iris()`.
- Nguồn: https://archive.ics.uci.edu/dataset/53/iris

#### Công việc xử lý

- Tải dữ liệu, kiểm tra số mẫu, số đặc trưng, số lớp, kiểu dữ liệu, giá trị thiếu và cột định danh.
- Xây dựng các hàm tải và tiền xử lý thống nhất, trả về `X`, `y` và thông tin nguồn dữ liệu.
- Ưu tiên phương pháp tiền xử lý được tác giả mô tả. Nếu thiếu thông tin, ghi rõ lựa chọn của nhóm; không khẳng định đã khôi phục đúng dữ liệu gốc.
- Ghi nhận nguồn, tên tệp, phiên bản, kích thước, quy tắc xử lý, cấu hình và mã kiểm tra dữ liệu nếu có.
- Không thay đổi nhãn hoặc loại bỏ mẫu chỉ để kết quả khớp bài báo. Không sử dụng nhãn thật để tối ưu GDPC.
- Kiểm thử dữ liệu trước và sau tiền xử lý; bảo đảm các thuật toán đối chứng sử dụng cùng dữ liệu.
- Dữ liệu lớn, nếu có, lưu trên Hugging Face hoặc Kaggle và bổ sung liên kết theo đề bài.

#### Các vấn đề cần xác minh trước khi chạy Bảng 6

- Thyroid: chọn đúng phiên bản New Thyroid có 215 mẫu.
- Ecoli: nguồn UCI ghi 7 đặc trưng, bài báo ghi 8; cần kiểm tra cách tác giả đếm cột.
- Machine: nguồn UCI là dữ liệu hồi quy; chưa xác định quy tắc tạo 8 lớp trong bài báo.
- Hayes-Roth: kiểm tra việc dùng riêng 132 mẫu huấn luyện.
- Segment: xác minh việc kết hợp dữ liệu và lựa chọn 18 đặc trưng.
- Pendigits: nguồn UCI có 10.992 mẫu, 16 đặc trưng, 10 lớp; thông số 20.000 mẫu, 16 đặc trưng, 26 lớp lại trùng với [Letter Recognition](https://archive.ics.uci.edu/dataset/59/letter+recognition). Đây chỉ là nghi vấn, chưa xác nhận tác giả ghi nhầm. Không tự ý thay thế hoặc coi dữ liệu khác là dữ liệu gốc. Nếu không giải quyết được, đánh dấu phần thực nghiệm tương ứng chưa thể tái hiện chính xác và thống nhất phương án với giảng viên.

**Đầu ra:** `src/data.py`, dữ liệu, thông tin nguồn và bộ kiểm thử dữ liệu.

### TASK 03 — Core Algorithm: Cài đặt GDPC

Tự cài đặt thuật toán dựa trên Mục 3, công thức (4)–(6) và ba mã giả trong bài báo.

- Chia dữ liệu thành nhóm nhỏ dựa vào khoảng cách tới điểm đại diện và ngưỡng `dc`.
- Tính mật độ nhóm bằng số điểm trong nhóm trừ 1.
- Xác định ngưỡng mật độ từ các nhóm có mật độ khác 0; phân biệt nhóm lõi và nhóm biên.
- Gộp nhóm lõi theo điều kiện bắc cầu và tự động lựa chọn tâm cụm.
- Gán nhóm biên gần vùng lõi; gán các nhóm biên còn lại có mật độ khác 0 theo tâm gần nhất; đánh dấu nhóm mật độ 0 còn lại là nhiễu.
- Hỗ trợ `dc` và `core_ratio` (mặc định 0.7); cung cấp nhãn, tâm cụm, số nhóm lõi/biên và thông tin nhiễu.
- Ghi rõ cách xử lý trường hợp bằng nhau, thứ tự duyệt, nhiều nhóm thỏa điều kiện và không tồn tại nhóm lõi; giữ đúng quy trình tác giả trong phạm vi mô tả.
- Kiểm thử từng thành phần, dữ liệu rỗng, điểm trùng, một điểm và các trường hợp biên. Đối chiếu ví dụ Mục 3.5; ví dụ thiếu tọa độ số và có chỉ số điểm không nhất quán, nên không coi dữ liệu minh họa tự tạo là bản gốc chính xác.
- Tối ưu bộ nhớ và thời gian mà không thay đổi bản chất thuật toán.

**Tài liệu:** https://doi.org/10.1155/2022/4176101

**Đầu ra:** `src/gdpc.py` và bộ kiểm thử GDPC.

### TASK 04 — Baseline DPC: Cài đặt DPC

- Cài đặt khoảng cách giữa các điểm, mật độ cục bộ và khoảng cách tới điểm có mật độ cao hơn.
- Xây dựng biểu đồ quyết định, quy tắc lựa chọn tâm và quy trình gán nhãn.
- Ghi rõ quy tắc chọn tâm, xử lý mật độ bằng nhau và điều kiện nếu dùng số cụm cho trước; không giả định các quy tắc này đã được tác giả GDPC công bố.
- Kiểm thử tính đúng đắn, khả năng tái lập và khả năng xử lý tập dữ liệu lớn. Quản lý bộ nhớ khi tính khoảng cách.

**Tài liệu DPC:** https://doi.org/10.1126/science.1242072

**Đầu ra:** `src/dpc.py` và bộ kiểm thử DPC.

### TASK 05 — Baselines & Evaluation: Thuật toán đối chứng và đánh giá

- **K-Means:** sử dụng `sklearn.cluster.KMeans`; cấu hình số cụm, cách khởi tạo, số lần khởi tạo và điều kiện hội tụ.
- **FCM (Fuzzy C-Means — phân cụm mờ):** cài đặt ma trận mức độ thuộc cụm, cập nhật tâm và mức độ thuộc cụm, điều kiện hội tụ và chuyển sang nhãn rời rạc để đánh giá.
- **ACC:** độ chính xác phân cụm sau ghép nhãn bằng thuật toán Hungarian.
- **ARI:** mức độ tương đồng giữa phân cụm và nhãn thật có hiệu chỉnh yếu tố ngẫu nhiên.
- **NMI:** mức độ thông tin chung giữa kết quả phân cụm và nhãn thật.
- **Homogeneity:** độ thuần nhất của cụm, dùng để đối chiếu Bảng 6.
- **Runtime:** thời gian thực thi, tính bằng giây.
- **Độ lệch tương đối:** `abs(reproduced - original) / abs(original) * 100%`; nếu giá trị gốc bằng 0, ghi không xác định và báo thêm sai lệch tuyệt đối. Không tính ACC đối chiếu nếu bài báo không có giá trị gốc.
- Thống nhất cách đánh giá điểm nhiễu, số cụm khác số lớp, cách ghép nhãn và các trường hợp biên; không loại điểm nhiễu khỏi mẫu đánh giá mà không ghi rõ.
- Xây dựng hàm vẽ biểu đồ, xuất số liệu và kiểm thử độ đo.

**Tài liệu:**

- K-Means: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html
- FCM: https://doi.org/10.1016/0098-3004(84)90020-7
- Đánh giá phân cụm: https://scikit-learn.org/stable/modules/clustering.html#clustering-performance-evaluation

**Đầu ra:** `src/kmeans.py`, `src/fcm.py`, `src/metrics.py`, `src/visualization.py` và các bộ kiểm thử.

### TASK 06 — Experiment 01: Tái hiện chất lượng phân cụm

**Thực nghiệm cốt lõi thứ nhất:** Mục 4.1.2, Bảng 6, trang 9–10.

- Sử dụng đầy đủ 8 tập dữ liệu ở TASK 02, với các giá trị `dc` công bố trong Bảng 6. Giải quyết các khác biệt dữ liệu trước khi tuyên bố tái hiện đầy đủ.
- Chạy GDPC, DPC, K-Means và FCM trên cùng phiên bản dữ liệu và quy trình tiền xử lý.
- Tính ARI, NMI, Homogeneity như tác giả; bổ sung ACC theo yêu cầu đồ án.
- Tái tạo Bảng 6, so sánh từng kết quả với số liệu gốc, tính sai lệch tương đối và phân tích nguyên nhân.
- Nếu không thể xác minh đúng một bộ dữ liệu hoặc một cấu hình, ghi trạng thái chưa tái hiện chính xác; không điền kết quả giả hoặc coi số liệu thay thế là số liệu tương đương.
- Lưu cấu hình và kết quả trên W&B; xây dựng notebook Colab và xác minh truy cập công khai.

**Đầu ra:** `notebooks/01_clustering_performance.ipynb`, `results/clustering_performance.csv`, `results/clustering_comparison.csv`.

### TASK 07 — Experiment 02: Tái hiện tốc độ xử lý

**Thực nghiệm cốt lõi thứ hai:** Mục 4.2.1, Hình 9, trang 10–11.

- Sử dụng Two Moons từ TASK 02: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html
- Khảo sát 2.000, 4.000, 6.000, 8.000 và 10.000 mẫu, kiểm tra lại các mốc thực nghiệm từ hình gốc.
- Chạy GDPC và DPC trên cùng dữ liệu, phần cứng, phạm vi đo thời gian và cấu hình môi trường.
- Đề xuất chạy mỗi cấu hình 5 lần, tính trung bình và độ lệch chuẩn; số lần lặp là lựa chọn của nhóm.
- Kiểm tra thêm ACC, ARI, NMI và số cụm để tránh kết luận thuật toán nhanh hơn chỉ vì kết quả phân cụm kém.
- Tái tạo biểu đồ Hình 9; đối chiếu xu hướng và sai lệch với bài báo. Nếu chỉ đọc được thời gian xấp xỉ từ hình, đánh dấu là số liệu ước lượng.
- Lưu kết quả trên W&B; xây dựng notebook Colab và xác minh truy cập công khai.

**Đầu ra:** `notebooks/02_runtime_comparison.ipynb`, `results/runtime_comparison.csv`, `figures/runtime_comparison.png`.

### TASK 08 — Experiment 03: Khảo sát thành phần kỹ thuật

**Thực nghiệm tự thiết kế (Ablation Study — nghiên cứu loại bỏ hoặc thay đổi thành phần).**

Khảo sát tỷ lệ 70% dùng để xác định ngưỡng mật độ nhóm lõi trong công thức (5) của bài báo. Thay hệ số 0.7 bằng `core_ratio` và khảo sát các giá trị 0.3, 0.5, 0.7, 0.9, 1.0.

- Zoo: https://archive.ics.uci.edu/dataset/111/zoo
- Two Moons: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html
- Sử dụng GDPC gốc với tỷ lệ 70% làm mốc; giữ nguyên dữ liệu, `dc`, thứ tự điểm và các điều kiện khác khi so sánh.
- Đo ACC, ARI, NMI, Homogeneity, thời gian chạy, số nhóm lõi/biên, số cụm và số điểm nhiễu.
- Vẽ biểu đồ và nhận xét tác động của tỷ lệ xác định nhóm lõi.
- Không thay bằng khảo sát riêng `dc`, vì tác giả đã thực hiện nội dung này trong Bảng 8.
- Lưu kết quả trên W&B; xây dựng notebook Colab và xác minh truy cập công khai.

**Đầu ra:** `notebooks/03_ablation_study.ipynb`, `results/ablation_study.csv`, `figures/ablation_study.png`.

### TASK 09 — Experiment 04: Đánh giá trên tập dữ liệu mới

**Thực nghiệm tự thiết kế:** đánh giá khả năng áp dụng GDPC ngoài các tập dữ liệu trong bài báo.

- Iris: https://archive.ics.uci.edu/dataset/53/iris
- Sử dụng dữ liệu từ TASK 02; chọn `dc` bằng quy tắc không tối ưu trực tiếp theo nhãn thật.
- Chạy GDPC, DPC, K-Means và FCM; tính ACC, ARI, NMI, Homogeneity và thời gian chạy.
- Trực quan hóa bằng PCA (phân tích thành phần chính, dùng để giảm chiều dữ liệu khi vẽ). Mặc định thuật toán vẫn phân cụm trên cả 4 đặc trưng.
- Phân tích khả năng áp dụng trên dữ liệu mới và những hạn chế quan sát được.
- Lưu kết quả trên W&B; xây dựng notebook Colab và xác minh truy cập công khai.

**Đầu ra:** `notebooks/04_new_dataset.ipynb`, `results/new_dataset.csv`, `figures/new_dataset_comparison.png`.

### TASK 10 — Final Integration: Tích hợp và hoàn thiện dự án

- Tích hợp mã nguồn của các thành viên, kiểm thử đầu vào/đầu ra và kiểm tra toàn bộ luồng thực nghiệm.
- Đảm bảo bốn notebook Jupyter mở được trên Google Colab, có ô Markdown giải thích từng bước và chạy Run All không lỗi.
- Kiểm tra việc ghi cấu hình, kết quả và thông tin môi trường trên W&B.
- Đối chiếu với mã nguồn gốc nếu truy cập được; nếu không, ghi rõ hạn chế và đối chiếu với bài báo.
- Tổng hợp bảng, biểu đồ, sai lệch và tài liệu phục vụ báo cáo; không sao chép hình từ bài báo.
- Hoàn thiện README, thông tin thành viên, phân công, liên kết công khai của Colab/W&B, hướng dẫn cài đặt và chạy.
- Đính kèm `Report.pdf` ở thư mục gốc và PDF bài báo ở `paper/paper.pdf`.
- Kiểm tra kho GitHub công khai, không chứa khóa API, thông tin đăng nhập hoặc dữ liệu không được phép chia sẻ.

**Đầu ra:** Dự án hoàn chỉnh, sẵn sàng nộp và vấn đáp.

### Thứ tự triển khai

```mermaid
flowchart TD
    T1[01 · Base] --> T2[02 · Dataset]
    T1 --> T3[03 · GDPC]
    T1 --> T4[04 · DPC]
    T1 --> T5[05 · K-Means / FCM / Đánh giá]
    T2 --> R[Thành phần sẵn sàng]
    T3 --> R
    T4 --> R
    T5 --> R
    R --> T6[06 · Chất lượng]
    R --> T7[07 · Tốc độ]
    R --> T8[08 · Khảo sát thành phần]
    R --> T9[09 · Dữ liệu mới]
    T6 --> T10[10 · Tích hợp]
    T7 --> T10
    T8 --> T10
    T9 --> T10
```

TASK 02–05 có thể làm song song sau khi thống nhất giao diện tại TASK 01. TASK 06–09 triển khai khi các thành phần cần thiết sẵn sàng. TASK 03 và TASK 06 có khối lượng lớn hơn; cân đối theo công sức thực tế thay vì chia đều số lượng task.
