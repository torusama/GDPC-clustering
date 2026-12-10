## Nhận xét



### zoo

Mốc 70%: ACC=0.861386, ARI=0.852476, NMI=0.862355, Homogeneity=0.902323; 7 cụm, 6 điểm noise, 20 nhóm lõi và 34 nhóm biên.

- 30%: ngưỡng 3, 6 nhóm lõi, 4 cụm, 18 noise; ΔARI=-0.091221. Các metric có thay đổi so với mốc 70%.

- 50%: ngưỡng 2, 11 nhóm lõi, 4 cụm, 17 noise; ΔARI=-0.073812. Các metric có thay đổi so với mốc 70%.

- 90%: ngưỡng 1, 20 nhóm lõi, 7 cụm, 6 noise; ΔARI=+0.000000. Bốn metric trùng mốc 70%.

- 100%: ngưỡng 1, 20 nhóm lõi, 7 cụm, 6 noise; ΔARI=+0.000000. Bốn metric trùng mốc 70%.

Runtime một lần fit mỗi cấu hình: 0.003039–0.003688 giây.



### two_moons

Mốc 70%: ACC=0.999500, ARI=0.998000, NMI=0.994296, Homogeneity=0.994295; 2 cụm, 0 điểm noise, 19 nhóm lõi và 9 nhóm biên.

- 30%: ngưỡng 115, 8 nhóm lõi, 4 cụm, 0 noise; ΔARI=-0.493367. Các metric có thay đổi so với mốc 70%.

- 50%: ngưỡng 80, 13 nhóm lõi, 3 cụm, 0 noise; ΔARI=-0.112293. Các metric có thay đổi so với mốc 70%.

- 90%: ngưỡng 2, 25 nhóm lõi, 2 cụm, 0 noise; ΔARI=+0.000000. Bốn metric trùng mốc 70%.

- 100%: ngưỡng 2, 25 nhóm lõi, 2 cụm, 0 noise; ΔARI=+0.000000. Bốn metric trùng mốc 70%.

Runtime một lần fit mỗi cấu hình: 0.036572–0.040958 giây.



Tỷ lệ ảnh hưởng việc chọn nhóm lõi, từ đó ảnh hưởng gộp nhóm và gán biên. Ngưỡng có thể giữ nguyên khi nhiều nhóm cùng mật độ. Nhãn khác nhau vẫn có thể cho cùng metric, vì vậy metric bằng nhau không chứng minh hai phân hoạch giống nhau.

Hai dataset và một seed chỉ cho phép nhận xét độ nhạy trong điều kiện đã cố định. Không đủ cơ sở khẳng định 70% luôn tối ưu. Mỗi runtime là một lần fit, không có độ lệch chuẩn; chênh lệch nhỏ không chứng minh tăng tốc. Chỉ diễn giải runtime trong môi trường Colab của lượt đo này.
