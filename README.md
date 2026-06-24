# Ứng dụng mô phỏng đồ thị và trực quan hóa thuật toán tối ưu
Bài tập lớn môn Cấu trúc rời rạc - Trường Đại học Giao thông Vận tải TP.HCM (UTH)

## Giới thiệu dự án
Dự án này xây dựng một phần mềm máy tính (Desktop Application) bằng Python và PyQt6, cho phép vẽ đồ thị trực quan bằng chuột (GUI) và mô phỏng từng bước chạy của các thuật toán lý thuyết đồ thị. Phần mềm giúp học sinh, sinh viên dễ dàng quan sát cách hoạt động của các giải thuật thông qua màu sắc và bảng nhật ký giải thích chi tiết.

## Công nghệ sử dụng
* Ngôn ngữ lập trình: Python (>= 3.10)
* Giao diện đồ họa (GUI): PyQt6 (sử dụng QPainter vẽ trực tiếp trên Canvas)
* Quản lý đồ thị: NetworkX (để kiểm tra hình học và hỗ trợ một số cấu trúc thuật toán nâng cao)
* Trí tuệ nhân tạo (AI): Sử dụng **Gemini 2.5 Flash API** (qua giao thức HTTPS thuần không cần cài đặt thêm SDK) để nhận diện đồ thị từ hình ảnh.

## Các tính năng chính

### Các tính năng cơ bản
* Vẽ đồ thị trực quan trên Canvas: Click đúp chuột để tạo đỉnh, chọn đỉnh đầu và cuối để nối cạnh, nhấp đúp cạnh để nhập trọng số.
* **Nhận diện đồ thị từ ảnh chụp bằng AI (Miễn phí):** Tải lên hoặc chụp ảnh đồ thị vẽ tay/vẽ máy, hệ thống tự động phân tích và chuyển đổi thành cấu trúc đồ thị hoàn chỉnh (tự động nhận diện đỉnh, cạnh, hướng, trọng số và bố trí tọa độ hợp lý).
* Nhập dữ liệu từ bàn phím: Nhập danh sách cạnh theo cú pháp "ĐỉnhĐầu ĐỉnhCuối TrọngSố".
* Lưu và đọc đồ thị: Hỗ trợ lưu cấu hình đồ thị hiện tại xuống file văn bản và đọc lại để hiển thị lên Canvas.
* Duyệt đồ thị: Duyệt theo chiều rộng (BFS) và duyệt theo chiều sâu (DFS).
* Kiểm tra đồ thị hai phía (Bipartite Graph): Áp dụng thuật toán tô hai màu để kiểm tra và chỉ ra cạnh bị xung đột nếu không phải đồ thị hai phía.
* Biểu diễn đồ thị song song: Đồng bộ hiển thị đồng thời cả Ma trận kề, Danh sách kề và Danh sách cạnh thông qua một hộp thoại đè lên màn hình.

### Trực quan hóa thuật toán nâng cao
Các thuật toán dưới đây đều được chạy mô phỏng từng bước (Play, Pause, chạy từng bước Next Step, chỉnh tốc độ) và hiển thị log giải thích chi tiết:
* Thuật toán Prim: Tìm cây khung nhỏ nhất (MST) trên đồ thị vô hướng.
* Thuật toán Kruskal: Tìm cây khung nhỏ nhất dựa trên việc sắp xếp cạnh và sử dụng Union-Find tránh chu trình.
* Thuật toán Dijkstra: Tìm đường đi ngắn nhất giữa hai đỉnh nguồn - đích (không có cạnh âm).
* Thuật toán Bellman-Ford: Tìm đường đi ngắn nhất (chấp nhận cạnh âm) và phát hiện chu trình âm.
* Thuật toán Ford-Fulkerson (Edmonds-Karp): Tìm luồng cực đại từ đỉnh phát đến đỉnh thu trên đồ thị có hướng.
* Thuật toán Fleury: Tìm chu trình hoặc đường đi Euler (tránh cạnh cầu).
* Thuật toán Hierholzer: Tìm chu trình Euler bằng ngăn xếp.

## Cấu trúc mã nguồn
Dự án được tổ chức như sau:
* core/: Quản lý cấu trúc dữ liệu đồ thị (Graph, Node, Edge) và đọc/ghi file.
* algorithms/: Chứa các thuật toán xử lý trả về trạng thái từng bước (sử dụng yield).
* ui/: Các file giao diện PyQt6 (Canvas vẽ đồ thị, panel điều khiển, các hộp thoại log overlay).
* styles/: Chứa file định dạng giao diện sáng (Light Mode).
* main.py: File khởi chạy chương trình.

## Hướng dẫn cài đặt và chạy

1. Tải dự án về máy:
```bash
git clone https://github.com/dkhoii04/cau-truc-roi-rac.git
cd cau-truc-roi-rac
```

2. Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

3. Cấu hình Gemini API Key (Không bắt buộc - Chỉ khi cần dùng tính năng AI nhận diện ảnh):
   - **Bước 1:** Truy cập [Google AI Studio](https://aistudio.google.com/app/apikey) và tạo một API Key miễn phí (Free API Key - không cần thẻ tín dụng).
   - **Bước 2:** Chạy ứng dụng, chọn **Trợ Giúp -> 🔑 Cấu hình Gemini API Key...** trên thanh menu và dán API Key vào. Key sẽ được tự động lưu vào file `config.json` trên máy tính của bạn (được đặt trong `.gitignore` để tránh bị lộ lên GitHub).

4. Chạy chương trình:
```bash
python main.py
```
