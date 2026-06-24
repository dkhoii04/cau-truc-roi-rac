"""
core/ai_vision.py
=================
Module sử dụng Gemini Vision API (gói Free) để chuyển đổi hình ảnh đồ thị thành JSON.
Sử dụng thư viện chuẩn urllib để không cần cài thêm dependency.
"""

import base64
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

CONFIG_FILE = Path(__file__).parent.parent / "config.json"


def load_api_key() -> str:
    """Đọc Gemini API Key từ file config.json cục bộ."""
    if not CONFIG_FILE.exists():
        return ""
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("gemini_api_key", "").strip()
    except Exception:
        return ""


def save_api_key(api_key: str) -> None:
    """Lưu Gemini API Key vào file config.json cục bộ."""
    data = {}
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass
    data["gemini_api_key"] = api_key.strip()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def analyze_graph_image(image_path: str, api_key: str) -> dict:
    """
    Gửi ảnh đồ thị sang Gemini API và trả về cấu trúc đồ thị dạng JSON.
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy file ảnh: {image_path}")

    # Đọc ảnh và chuyển sang Base64
    with open(path, "rb") as f:
        img_data = base64.b64encode(f.read()).decode("utf-8")

    # Xác định MIME type
    ext = path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    elif ext == ".png":
        mime = "image/png"
    elif ext == ".webp":
        mime = "image/webp"
    else:
        mime = "image/jpeg"

    # Xây dựng prompt chi tiết
    prompt = (
        "Hãy phân tích hình ảnh đồ thị này và trích xuất cấu trúc đồ thị dưới dạng JSON.\n"
        "Đồ thị có thể vẽ tay hoặc in, vô hướng hoặc có hướng, có trọng số hoặc không.\n\n"
        "Yêu cầu định dạng JSON trả về phải khớp hoàn toàn với cấu trúc sau:\n"
        "{\n"
        "  \"metadata\": {\n"
        "    \"directed\": true/false (true nếu đồ thị có hướng / có mũi tên; ngược lại false),\n"
        "    \"weighted\": true/false (true nếu các cạnh có số ghi trọng số kèm theo; ngược lại false)\n"
        "  },\n"
        "  \"nodes\": [\n"
        "    {\"label\": \"A\", \"x\": 300, \"y\": 150},\n"
        "    ...\n"
        "  ],\n"
        "  \"edges\": [\n"
        "    {\"source\": \"A\", \"target\": \"B\", \"weight\": 5.0},\n"
        "    ...\n"
        "  ]\n"
        "}\n\n"
        "Lưu ý quan trọng:\n"
        "1. Đồ thị có thể có nhãn đỉnh bất kỳ (như A, B, C hoặc 1, 2, 3 hoặc bất kỳ chữ/số nào).\n"
        "2. Hãy ước lượng tọa độ x (từ 50 đến 800) và y (từ 50 đến 600) của các đỉnh để các đỉnh phân bố đều, không bị chồng chéo lên nhau trên canvas.\n"
        "3. Trả về DUY NHẤT mã JSON thô, không viết thêm bất kỳ lời giải thích nào ngoài mã JSON đó."
    )

    # Payload gửi Gemini API
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {
                        "inlineData": {
                            "mimeType": mime,
                            "data": img_data
                        }
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }

    # Gọi API
    # Sử dụng mô hình gemini-2.5-flash cho độ chính xác và tốc độ tốt nhất ở gói Free
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    # Bỏ qua xác thực chứng chỉ SSL nếu hệ thống Python của user bị lỗi chứng chỉ (rất phổ biến trên Windows)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=45) as response:
            resp_data = json.loads(response.read().decode("utf-8"))
            
            # Trích xuất nội dung văn bản trả về
            text_out = resp_data["candidates"][0]["content"]["parts"][0]["text"].strip()
            
            # Xử lý nếu AI trả về markdown code blocks
            if text_out.startswith("```"):
                lines = text_out.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                text_out = "\n".join(lines).strip()
            
            # Parse cấu trúc đồ thị JSON
            graph_data = json.loads(text_out)
            return graph_data

    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8")
        try:
            err_json = json.loads(err_body)
            err_msg = err_json.get("error", {}).get("message", err_body)
        except Exception:
            err_msg = err_body
        raise Exception(f"Lỗi API Gemini (HTTP {e.code}): {err_msg}")
    except Exception as e:
        raise Exception(f"Lỗi khi gửi yêu cầu đến Gemini: {str(e)}")
