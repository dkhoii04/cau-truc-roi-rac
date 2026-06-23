# YÊU CẦU BÀI TẬP LỚN: XÂY DỰNG ỨNG DỤNG ĐỒ THỊ VÀ THUẬT TOÁN TỐI ƯU

* **Ngôn ngữ chính:** Python (>= 3.10)
* **Giao diện (UI):** PyQt5 / PyQt6 / Tkinter kết hợp NetworkX / Matplotlib (để vẽ đồ thị)

---

## I. QUY ƯỚC BIỂU DIỄN VÀ NHẬP LIỆU BÀN PHÍM

Ứng dụng cần hỗ trợ các phương thức nhập liệu linh hoạt sau:
* **Nhập bằng đồ họa:** Cho phép click chuột trên màn hình để tạo các đỉnh (Node) và kéo chuột giữa các đỉnh để tạo cạnh (Edge).
* **Nhập bằng chuỗi/văn bản:** Cho phép người dùng nhập trực tiếp danh sách cạnh kèm trọng số qua ô text theo cấu trúc: `ĐỉnhĐầu ĐỉnhCuối TrọngSố` (Ví dụ: `A B 5` hoặc `1 2 10`).
* **Hỗ trợ đầy đủ:** Đồ thị vô hướng và đồ thị có hướng, đồ thị có trọng số và không có trọng số.

---

## II. NỘI DUNG ĐỀ BÀI CHI TIẾT

### PHẦN CƠ BẢN

#### 1. Vẽ đồ thị trực quan
* Hiển thị trực quan các đỉnh và các cạnh trên không gian 2D của ứng dụng.
* Hỗ trợ đồ thị vô hướng (đường thẳng nối giữa 2 đỉnh) và đồ thị có hướng (đường thẳng có mũi tên chỉ hướng).

#### 2. Lưu và đọc đồ thị
* Xuất/Lưu cấu hình đồ thị hiện tại (dạng ma trận kề hoặc danh sách cạnh) xuống file dạng `.txt` hoặc `.json`.
* Đọc file dữ liệu đồ thị có sẵn để tái tạo và hiển thị lại trực quan lên giao diện.

#### 3. Tìm đường đi ngắn nhất
* Cho phép chọn Đỉnh nguồn (Source) và Đỉnh đích (Target).
* Áp dụng và hiển thị kết quả đường đi ngắn nhất bằng thuật toán **Dijkstra** (hoặc **Bellman-Ford / Moore-Dijkstra**).

#### 4. Duyệt đồ thị theo các chiến lược
* Thực hiện duyệt đồ thị theo hai thuật toán cơ bản: **BFS** (Duyệt theo chiều rộng) và **DFS** (Duyệt theo chiều sâu).
* Hiển thị thứ tự các đỉnh được duyệt hoặc đổi màu các đỉnh theo thứ tự thời gian thực để người dùng dễ quan sát.

#### 5. Kiểm tra một đồ thị có phải là đồ thị 2 phía không?
* Chạy thuật toán kiểm tra tính chất đồ thị hai phía (Bipartite Graph) bằng phương pháp tô 2 màu (Two-coloring) dùng BFS hoặc DFS.
* Đưa ra kết luận đồ thị có phải là đồ thị 2 phía hay không và hiển thị thông báo trực quan.

#### 6. Chuyển đổi qua lại giữa các phương pháp biểu diễn đồ thị
* Tự động đồng bộ và hiển thị dữ liệu đồ thị đồng thời qua 3 cấu trúc dữ liệu:
  $$	ext{Ma trận kề} \longleftrightarrow 	ext{Danh sách kề} \longleftrightarrow 	ext{Danh sách cạnh}$$

---

### PHẦN NÂNG CAO (TRỰC QUAN HÓA CÁC THUẬT TOÁN)

Mỗi thuật toán nâng cao cần được mô phỏng từng bước (Step-by-step visualization) như đổi màu cạnh/đỉnh đang xét, hiển thị bảng trạng thái tính toán.

#### 7.1. Thuật toán Prim
* Tìm cây khung nhỏ nhất (Minimum Spanning Tree) của đồ thị vô hướng liên thông. Mô phỏng quá trình chọn đỉnh và cạnh có trọng số nhỏ nhất kết hợp vào cây.

#### 7.2. Thuật toán Kruskal
* Tìm cây khung nhỏ nhất bằng cách sắp xếp các cạnh theo trọng số tăng dần. Mô phỏng quá trình duyệt các cạnh, kiểm tra xem có tạo chu trình hay không (Disjoint-set) rồi thêm vào cây.

#### 7.3. Thuật toán Ford-Fulkerson
* Tìm luồng cực đại (Maximum Flow) trong mạng. Mô phỏng quá trình tìm đường tăng luồng từ nguồn (Source) đến đích (Sink) và cập nhật đồ thị dư (Residual graph).

#### 7.4. Thuật toán Fleury
* Tìm chu trình Euler hoặc đường đi Euler trên đồ thị bằng cách duyệt các cạnh, ưu tiên không đi qua các cạnh cầu (Bridge) trừ khi bắt buộc.

#### 7.5. Thuật toán Hierholzer
* Tìm chu trình Euler hiệu quả hơn bằng cách tìm các chu trình con rồi nối ghép chúng lại với nhau. Mô phỏng quá trình dùng cấu trúc ngăn xếp (Stack) để đẩy và lấy các đỉnh ra.

---

## III. KIẾN TRÚC MÃ NGUỒN ĐỊNH HƯỚNG CHO AI
1. **Module Core (Cấu trúc dữ liệu):** Sử dụng các cấu trúc lưu trữ đồ thị chuẩn (Object-oriented: lớp `Graph`, lớp `Node`, lớp `Edge`). Tách biệt phần thuật toán xử lý ra khỏi giao diện đồ họa.
2. **Module Thuật toán:** Các thuật toán cơ bản (BFS, DFS, Dijkstra, Bipartite) và nâng cao (Prim, Kruskal, Ford-Fulkerson, Fleury, Hierholzer) nhận đầu vào là đối tượng Graph và trả về kết quả từng bước (generator/yield hoặc list trạng thái) để phục vụ cho việc chạy hiệu ứng (animation).
3. **Module View (UI):** Tạo giao diện chính gồm khu vực vẽ đồ thị (Canvas), bảng hiển thị ma trận/danh sách kề, các nút kích hoạt thuật toán và thanh điều khiển tốc độ chạy từng bước (Play, Pause, Next Step).
