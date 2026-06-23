# HƯỚNG DẪN DEMO & KỊCH BẢN THUYẾT TRÌNH (CHIA CHO 5 NGƯỜI)
*Tài liệu hướng dẫn trực quan từng bước thao tác trên ứng dụng và tóm tắt thuật toán ngắn gọn.*

---

## 📋 ĐỀ MẪU DÙNG CHUNG (DÙNG ĐỂ COPY-PASTE NHANH KHI DEMO)

### Đề 1: Đồ thị vô hướng (Dùng cho BFS, DFS, Bipartite, Dijkstra, Bellman-Ford, Prim, Kruskal, Biểu diễn đồ thị)
```text
A B 4
A C 2
B C 1
B D 5
C D 8
```

### Đề 2: Đồ thị có hướng (Dùng cho Luồng cực đại Ford-Fulkerson)
*Thiết lập chế độ **Có hướng** trên thanh Sidebar trái trước khi nhập.*
```text
A B 10
A C 10
B C 2
B D 4
B E 8
C E 9
D F 10
E D 6
E F 10
```

### Đề 3: Đồ thị Euler (Dùng cho Fleury & Hierholzer)
*Đồ thị vô hướng liên thông có tất cả đỉnh đều bậc chẵn (hình phong bì).*
```text
A B 1
B C 1
C D 1
D A 1
A C 1
B D 1
```

---

## 🎙️ KỊCH BẢN VÀ THAO TÁC CỦA 5 THÀNH VIÊN

### 👤 NGƯỜI 1: GIỚI THIỆU CHUNG & THUẬT TOÁN DUYỆT (BFS & DFS)
*Phụ trách giới thiệu cách sử dụng Canvas cơ bản và 2 thuật toán duyệt cơ bản.*

#### 1. Thao tác Demo trên ứng dụng:
1. Nhấn nút **Xóa đồ thị** trên thanh Sidebar trái để dọn sạch Canvas.
2. Vẽ tay nhanh 2-3 đỉnh (Click đúp chuột lên màn hình vẽ) và nối cạnh (Click đỉnh này rồi click đỉnh kia).
3. Nhấn **Xóa đồ thị**. Copy **Đề 1 (Đồ thị vô hướng)** dán vào ô **Nhập danh sách cạnh**, rồi nhấn **Cập nhật đồ thị**.
4. Chọn thuật toán **BFS** trên panel phải. Chọn Đỉnh bắt đầu là `A`.
5. Điều chỉnh thanh tốc độ chạy thuật toán. Nhấn **Chạy tự động (Play)**. Quan sát đỉnh đổi màu khi duyệt: Xanh lá (đang xét) -> Xám (đã duyệt xong).
6. Nhấn **Reset**, chọn thuật toán **DFS** và bấm **Play** tương tự.

#### 2. Nội dung giải thích thuật toán:
*   **BFS (Breadth-First Search - Duyệt theo chiều rộng)**: Duyệt các đỉnh kề trước rồi mới đi xa hơn, sử dụng cấu trúc dữ liệu **Hàng đợi (Queue - FIFO)**. Thích hợp để tìm đường đi qua ít cạnh nhất.
*   **DFS (Depth-First Search - Duyệt theo chiều sâu)**: Đi sâu nhất có thể theo một nhánh trước khi quay lui, sử dụng **Ngăn xếp (Stack - LIFO)** hoặc đệ quy. Thích hợp để kiểm tra liên thông, chu trình.

#### 3. Lời thoại thuyết trình:
> "Chào Thầy và các bạn, em sẽ phụ trách phần mở đầu và demo tính năng vẽ đồ thị cũng như thuật toán duyệt BFS, DFS.
>
> Trên màn hình là giao diện Light Mode. Em có thể vẽ đồ thị nhanh bằng cách nhấp đúp chuột để tạo đỉnh, click-to-click để tạo cạnh. Hoặc em có thể copy danh sách cạnh từ đề bài dán vào khung text bên trái để cập nhật đồ thị tức thời.
>
> Khi em chọn **BFS** xuất phát từ đỉnh A và bấm Play, ứng dụng sẽ quét các đỉnh theo cấp độ chiều rộng: A sẽ duyệt B và C trước, rồi mới duyệt tới D. Khi đổi sang **DFS**, thuật toán sẽ đi sâu hết một nhánh: từ A đi xuống C, qua B rồi tới D trước khi quay lui. Màu sắc các đỉnh tự động thay đổi trực quan giúp người học dễ dàng nắm bắt."

---

### 👤 NGƯỜI 2: BIỂU DIỄN ĐỒ THỊ & ĐỒ THỊ HAI PHÍA (BIPARTITE)
*Phụ trách phần chuyển đổi cấu trúc dữ liệu đồ thị và giải thuật tô màu.*

#### 1. Thao tác Demo trên ứng dụng:
1. Sử dụng tiếp **Đề 1** đang có trên màn hình.
2. Nhấn nút **Biểu diễn đồ thị** dưới Footer. Một hộp thoại Overlay hiện lên giữa màn hình làm mờ xung quanh. Chỉ vào bảng Ma trận kề, Danh sách kề, Danh sách cạnh đang hiển thị. Click ra ngoài để đóng Overlay.
3. Chọn thuật toán **Bipartite (Đồ thị hai phía)** ở Panel bên phải.
4. Bấm **Chạy từng bước (Next Step)**. Quan sát các đỉnh lần lượt được tô màu đỏ và màu xanh da trời.
5. Vì đồ thị có chu trình tam giác lẻ `A-C-B`, thuật toán sẽ dừng lại và báo lỗi xung đột màu ở cạnh `B - C` (đều tô màu xanh).

#### 2. Nội dung giải thích thuật toán:
*   **Biểu diễn đồ thị**: Hệ thống tự động chuyển đổi đồng thời cấu trúc dữ liệu nội bộ qua 3 dạng: Ma trận kề, Danh sách kề và Danh sách cạnh để biểu diễn lên giao diện.
*   **Kiểm tra đồ thị 2 phía (Bipartite Graph)**: Một đồ thị là 2 phía nếu tập đỉnh có thể chia làm 2 tập độc lập sao cho không có cạnh nào nối giữa 2 đỉnh cùng tập. Thuật toán dùng BFS/DFS thực hiện **Tô hai màu (Two-coloring)**. Đồ thị không phải 2 phía khi và chỉ khi chứa chu trình độ dài lẻ.

#### 3. Lời thoại thuyết trình:
> "Em xin phép demo tính năng Biểu diễn đồ thị và kiểm tra Đồ thị 2 phía.
>
> Khi em nhấn nút 'Biểu diễn đồ thị', một cửa sổ Overlay đồng bộ sẽ hiển thị chi tiết ma trận kề, danh sách kề và danh sách cạnh của đồ thị hiện tại. Bất kỳ thay đổi nào trên Canvas cũng sẽ được cập nhật đồng bộ tại đây.
>
> Tiếp theo, để kiểm tra tính chất Đồ thị hai phía, em chạy thuật toán **Bipartite**. Thuật toán này tô xen kẽ hai màu Đỏ và Xanh cho các đỉnh liên tiếp. Ở đây, do tam giác A-B-C tạo ra chu trình độ dài lẻ (3 đỉnh), đỉnh B và C đều bị tô cùng màu xanh, dẫn đến xung đột trên cạnh B-C. Thuật toán phát hiện điều này và kết luận ngay đồ thị không phải đồ thị hai phía."

---

### 👤 NGƯỜI 3: TÌM ĐƯỜNG ĐI NGẮN NHẤT (DIJKSTRA & BELLMAN-FORD)
*Phụ trách nhóm thuật toán tìm đường đi tối ưu.*

#### 1. Thao tác Demo trên ứng dụng:
1. Sử dụng tiếp **Đề 1**. Chọn thuật toán **Dijkstra** trên Panel phải.
2. Chọn Đỉnh nguồn (Source) là `A`, Đỉnh đích (Target) là `D`.
3. Nhấn **Play** hoặc nhấn **Next Step** vài lần để chạy. Quan sát đỉnh đang xét đổi màu tím (đỉnh tối ưu được chọn từ tập đỉnh tạm thời).
4. Đường đi ngắn nhất cuối cùng từ `A -> C -> B -> D` với tổng trọng số bằng `8` được tô đậm màu đỏ trên Canvas.
5. Giải thích thêm thuật toán **Bellman-Ford**: Chọn thuật toán Bellman-Ford và giới thiệu khả năng xử lý cạnh trọng số âm.

#### 2. Nội dung giải thích thuật toán:
*   **Dijkstra**: Tìm đường đi ngắn nhất từ một đỉnh nguồn đến các đỉnh còn lại trên đồ thị không có cạnh trọng số âm. Thuật toán hoạt động theo nguyên lý tham lam (Greedy): liên tục chọn đỉnh có khoảng cách tạm thời nhỏ nhất để tối ưu hóa khoảng cách của các đỉnh kề (quá trình thư giãn cạnh - relaxation).
*   **Bellman-Ford**: Giải quyết bài toán tương tự nhưng hoạt động dựa trên quy hoạch động, chấp nhận đồ thị có trọng số âm. Thuật toán lặp qua tất cả các cạnh tối đa $|V|-1$ lần. Nếu ở lần lặp thứ $|V|$ khoảng cách vẫn tiếp tục giảm, đồ thị tồn tại chu trình âm (đường đi ngắn nhất không xác định vì có thể giảm vô hạn).

#### 3. Lời thoại thuyết trình:
> "Em xin trình bày về bài toán Tìm đường đi ngắn nhất qua Dijkstra và Bellman-Ford.
>
> Với đồ thị hiện tại, khi em tìm đường đi từ A đến D bằng **Dijkstra**, thuật toán sẽ chọn đỉnh A làm mốc (khoảng cách = 0), sau đó liên tục chọn đỉnh có khoảng cách nhỏ nhất tiếp theo để cập nhật lại khoảng cách cho các đỉnh lân cận. Kết quả cuối cùng tìm được đường đi ngắn nhất là A -> C -> B -> D với tổng độ dài là 8, được tô màu đỏ nổi bật.
>
> Bên cạnh Dijkstra chỉ chạy được với trọng số dương, ứng dụng của chúng em còn cài đặt thuật toán **Bellman-Ford**. Bellman-Ford cho phép tìm đường đi trên đồ thị có trọng số âm và có thể phát hiện chu trình âm bằng cách duyệt lặp toàn bộ cạnh của đồ thị."

---

### 👤 NGƯỜI 4: CÂY KHUNG NHỎ NHẤT (PRIM & KRUSKAL)
*Phụ trách nhóm thuật toán tìm cây bao trùm tối ưu trên đồ thị vô hướng liên thông.*

#### 1. Thao tác Demo trên ứng dụng:
1. Sử dụng tiếp **Đề 1**. Chọn thuật toán **Prim**. Chọn Đỉnh bắt đầu là `A`.
2. Bấm **Next Step** từng bước. Quan sát các đỉnh trong cây khung đổi sang màu vàng, các cạnh được chọn tô màu nổi bật.
3. Nhấn **Reset**. Chọn thuật toán **Kruskal**.
4. Bấm **Next Step**. Quan sát các cạnh được duyệt theo thứ tự trọng số tăng dần: `B-C` (1), `A-C` (2). Đến cạnh `A-B` (4), nó bị bỏ qua vì tạo chu trình khép kín với các cạnh đã chọn. Tiếp tục chọn cạnh `B-D` (5).

#### 2. Nội dung giải thích thuật toán:
*   **Prim**: Phát triển cây khung bằng cách xuất phát từ một đỉnh nguồn, liên tục chọn cạnh có trọng số nhỏ nhất nối một đỉnh thuộc cây khung hiện tại với một đỉnh nằm ngoài cây khung.
*   **Kruskal**: Tiếp cận theo cạnh. Sắp xếp tất cả cạnh tăng dần theo trọng số. Lần lượt duyệt qua các cạnh, dùng cấu trúc dữ liệu **Union-Find (Disjoint-Set)** để kiểm tra chu trình: nếu cạnh không tạo chu trình với các cạnh đã chọn trong cây khung thì nạp cạnh đó vào.

#### 3. Lời thoại thuyết trình:
> "Em xin trình bày về bài toán Tìm cây khung nhỏ nhất (MST) bằng hai thuật toán Prim và Kruskal.
>
> Thuật toán **Prim** tiếp cận theo đỉnh. Xuất phát từ đỉnh A, nó sẽ tìm cạnh nhỏ nhất nối từ A ra ngoài là A-C để nạp đỉnh C vào cây. Tiếp tục từ tập {A, C}, cạnh nhỏ nhất nối ra ngoài là C-B được chọn. Quá trình tiếp diễn cho đến khi nạp đủ tất cả các đỉnh vào cây khung.
>
> Ngược lại, **Kruskal** tiếp cận theo cạnh. Nó sắp xếp các cạnh tăng dần và chọn từ nhỏ đến lớn. Như trên màn hình, cạnh B-C (1) và A-C (2) được chọn trước. Cạnh A-B (4) dù nhỏ tiếp theo nhưng bị bỏ qua vì ứng dụng phát hiện nó tạo ra chu trình khép kín A-C-B. Kruskal sẽ nhảy sang chọn cạnh B-D (5) để hoàn tất cây khung."

---

### 👤 NGƯỜI 5: LUỒNG CỰC ĐẠI, ĐƯỜNG ĐI EULER & NHẬT KÝ BƯỚC
*Phụ trách nhóm thuật toán nâng cao và tính năng nhật ký chi tiết.*

#### 1. Thao tác Demo trên ứng dụng:
1. Chọn chế độ **Có hướng** (Directed) bên trái. Xóa đồ thị cũ, copy **Đề 2 (Đồ thị có hướng)** dán vào ô nhập liệu và nhấn **Cập nhật đồ thị**.
2. Chọn thuật toán **Ford-Fulkerson**. Đặt đỉnh phát (Source) là `A`, đỉnh thu (Sink) là `F`.
3. Nhấn **Play**. Nhìn các đường tăng luồng được tô sáng và luồng trên các cạnh cập nhật liên tục dưới dạng `Luồng / Khả năng thông qua` (ví dụ: `4/10`). Kết quả luồng cực đại = 14.
4. Nhấn **Xóa đồ thị**, chọn chế độ **Vô hướng** (Undirected). Copy **Đề 3 (Đồ thị Euler)** dán vào ô nhập liệu và nhấn **Cập nhật đồ thị**.
5. Chọn thuật toán **Hierholzer** (hoặc **Fleury**). Nhấn **Play** để chạy tìm chu trình Euler.
6. **Mở hộp thoại Nhật ký bước**: Nhấn nút **Nhật ký bước** ở Footer. Chỉ vào các dòng giải thích chi tiết hoạt động của thuật toán (được reset sạch sẽ mỗi lần đổi thuật toán và giải thích ngắn gọn, dễ hiểu cho người học).

#### 2. Nội dung giải thích thuật toán:
*   **Luồng cực đại (Ford-Fulkerson)**: Tìm luồng lớn nhất có thể truyền từ nguồn (Source) đến đích (Sink) trong mạng luồng. Thuật toán liên tục tìm đường đi còn dư khả năng thông qua (đường tăng luồng), tăng luồng dọc theo đường đó và cập nhật đồ thị dư (Residual Graph) cho đến khi không còn đường tăng luồng nào.
*   **Chu trình Euler**: Chu trình đi qua mọi cạnh của đồ thị đúng một lần và quay về đỉnh xuất phát. 
    *   **Fleury**: Đi tuần tự, chỉ đi qua cạnh cầu (cạnh mà nếu xóa đi đồ thị sẽ mất liên thông) khi không còn cạnh nào khác để đi.
    *   **Hierholzer**: Tìm các chu trình con bằng cấu trúc ngăn xếp (Stack), sau đó ghép nối các chu trình con lại để tạo thành chu trình Euler hoàn chỉnh.
*   **Hộp thoại Nhật ký bước**: Hiển thị bảng mô tả từng bước thực hiện thuật toán bằng ngôn ngữ tự nhiên rõ ràng để hỗ trợ giảng dạy trực quan.

#### 3. Lời thoại thuyết trình:
> "Cuối cùng, em xin trình bày về các thuật toán nâng cao và tiện ích Nhật ký bước của ứng dụng.
>
> Đối với bài toán Luồng cực đại **Ford-Fulkerson**, ứng dụng biểu diễn luồng trên cạnh dạng phân số (ví dụ: luồng hiện tại trên khả năng thông qua). Chương trình sẽ mô phỏng việc tìm các đường tăng luồng trên đồ thị dư để dồn thêm luồng từ nguồn A đến đích F cho đến khi đạt cực đại là 14.
>
> Với bài toán tìm chu trình Euler (đồ thị hình phong bì vẽ không nhấc bút), thuật toán **Hierholzer** sử dụng một Stack để lưu các chu trình con và ghép chúng lại một cách tối ưu.
>
> Tất cả các bước chạy của các thuật toán kể trên đều được ghi nhận chi tiết, dịch nghĩa dễ hiểu và hiển thị trong hộp thoại **Nhật ký bước** dạng Overlay mờ nền. Mỗi lần đổi thuật toán, nhật ký này tự động dọn dẹp để phục vụ cho lượt chạy mới, giúp người dùng không bị nhầm lẫn dữ liệu."

---

## 🛠️ CÁC FILE MÃ NGUỒN CHÍNH CẦN BIẾT ĐỂ TRẢ LỜI CÂU HỎI PHẢN BIỆN
*Nếu giáo viên hỏi "Đoạn code này nằm ở đâu?" hoặc "Cơ chế này chạy thế nào?":*

*   **Logic vẽ đồ họa của Canvas:** Nằm trong lớp `CanvasWidget` ở file `ui/canvas_widget.py`, sử dụng các sự kiện chuột `mousePressEvent`, `mouseMoveEvent`, `mouseReleaseEvent` để tính toán khoảng cách tọa độ đỉnh và vẽ lại bằng `QPainter`.
*   **Giao diện Overlay làm mờ nền:** Cài đặt bằng các widget tùy biến `LogOverlay` ở file `ui/log_overlay.py` và `ReprOverlay` ở file `ui/repr_overlay.py` vẽ một lớp nền xám bán trong suốt đè lên trên MainWindow.
*   **Cách mô phỏng chạy từng bước:** Các file thuật toán trong thư mục `algorithms/` không trả về kết quả ngay, mà dùng từ khóa `yield` để trả về từng bước (trạng thái đỉnh, màu sắc, thông tin mô tả log). Giao diện sử dụng một `QTimer` để kích hoạt vòng lặp tiếp nhận các `yield` này theo khoảng thời gian đặt trước.
*   **Vị trí lưu trữ các thuật toán:**
    *   **BFS & DFS (Duyệt đồ thị):** File `algorithms/traversal.py`
    *   **Bipartite (Kiểm tra đồ thị hai phía):** File `algorithms/bipartite.py`
    *   **Dijkstra & Bellman-Ford (Đường đi ngắn nhất):** File `algorithms/shortest_path.py`
    *   **Prim & Kruskal (Cây khung nhỏ nhất):** File `algorithms/spanning_tree.py`
    *   **Ford-Fulkerson (Luồng cực đại):** File `algorithms/max_flow.py`
    *   **Fleury & Hierholzer (Chu trình Euler):** File `algorithms/euler.py`
*   **Cấu trúc lưu trữ dữ liệu đồ thị:** Định nghĩa trong các lớp `Graph`, `Node`, `Edge` ở file `core/graph.py`. Các hàm xử lý đọc/ghi file đồ thị nằm ở file `core/graph_io.py`.
