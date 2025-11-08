import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI

# -------------------------------------------------------------------
# CÀI ĐẶT
# -------------------------------------------------------------------
app = Flask(__name__)
CORS(app) # Cho phép trang web gọi API

# Lấy API Key từ biến môi trường
api_key = os.environ.get("OPENAI_API_KEY")

if not api_key:
    print("="*50)
    print("CẢNH BÁO: Không tìm thấy OPENAI_API_KEY. Sẽ dùng dữ liệu GIẢ (mock).")
    print("="*50)
    client = None
else:
    client = OpenAI(api_key=api_key)

# -------------------------------------------------------------------
# HÀM GỌI API CỦA OPENAI (ĐÃ CẬP NHẬT HOÀN TOÀN)
# -------------------------------------------------------------------
def get_ai_analysis(user_data_list): # user_data_list là mảng JSON
    """
    Hàm này nhận mảng Q&A, dùng prompt mới và yêu cầu OpenAI trả về JSON.
    """
    
    # 1. Dữ liệu giả (mock data) nếu không có API key
    if not client:
        print("Đang dùng mock data (JSON format mới)")
        mock_response = {
            "primary": [
                {"title": "Kỹ sư phần mềm (Mock)", "reason": "Lý do: Bạn thích logic ('Số liệu, dữ liệu, logic') và công nghệ ('Rất thích công nghệ')."},
                {"title": "Nhà phân tích dữ liệu (Mock)", "reason": "Lý do: Bạn thích số liệu ('con_so') và tỉ mỉ ('Rất tỉ mỉ')."},
                {"title": "Chuyên gia an ninh mạng (Mock)", "reason": "Lý do: Bạn thích 'Tự mình nghiên cứu' và 'Tập trung cao độ tìm giải pháp'."}
            ],
            "extra": [
                {"title": "Quản lý dự án (Mock)", "reason": "Lý do: Lương cao, phù hợp một phần với kỹ năng tổ chức và 'Chuẩn bị kỹ' (câu A8)."},
                {"title": "Kỹ sư AI (Mock)", "reason": "Lý do: Lương rất cao, liên quan đến 'Rất thích công nghệ' (câu A6)."},
                {"title": "Tư vấn tài chính (Mock)", "reason": "Lý do: Lương cao, làm việc với 'con số' (câu A1) và 'thoải mái với số phức tạp' (câu B10)."}
            ]
        }
        return mock_response # Trả về Python dict

    # 2. PROMPT HỆ THỐNG MỚI (Theo yêu cầu của bạn)
    # (Tôi đã sửa lại cấu trúc JSON trong prompt để nó hợp lệ)
    system_prompt = """hay dong vai mot nguoi tu van huong nghiep co chuyen mon cao, va ban am hieu tat ca cac linh vuc, cac nghe nghiep trong xa hoi. dua vao danh sach cac cau hoi va cau tra loi tuong ung di kem prompt nay, hay phan tich va dua ra cac cau tra loi sau:
1. Top 3 nghanh nghe phu hop voi nguoi da tra loi cau hoi
2. ung voi moi nganh nghe,  hay viet kem theo ly do tai sao ban lai goi y nganh nghe do (dua vao tung cau hoi va cau tra loi ma nguoi dung da thuc hien)
3. Top 3 nganh nghe ma nguoi dung co the luu y kem theo ly do (tap trung vao nhung nganh nghe co muc luong cao va phu hop mot phan nao do voi nhung cau tra loi ma nguoi dung da thuc hien)
* OUTPUT: dang json co cau truc nhu sau:
{"primary": [{"title": "<cong viec>", "reason": "<ly do>"},
{"title": "<cong viec>", "reason": "<ly do>"},
{"title": "<cong viec>", "reason": "<ly do>"}], 
"extra": [{"title": "<cong viec>", "reason": "<ly do>"},
{"title": "<cong viec>", "reason": "<ly do>"},
{"title": "<cong viec>", "reason": "<ly do>"}]}
* INPUT DATA:
""" 
    
    # 3. DỮ LIỆU ĐẦU VÀO (Prompt của người dùng)
    # Chuyển toàn bộ mảng JSON nhận được thành một chuỗi
    input_data_string = json.dumps(user_data_list, ensure_ascii=False, indent=2)
    user_prompt = input_data_string

    try:
        # 4. GỌI API OPENAI
        response = client.chat.completions.create(
            model="gpt-4o-mini", # (hoặc gpt-4o)
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt} # Gửi dữ liệu JSON làm prompt
            ],
            # Yêu cầu OpenAI trả lời BẮT BUỘC bằng JSON
            response_format={"type": "json_object"}, 
            temperature=0.5 # Giảm nhiệt độ để AI tuân thủ định dạng
        )
        
        # 5. Phân tích (Parse) JSON từ phản hồi của AI
        analysis_json = json.loads(response.choices[0].message.content)
        return analysis_json # Trả về Python dict
    
    except Exception as e:
        print(f"Lỗi khi gọi OpenAI hoặc parse JSON: {e}")
        # Trả về lỗi có cấu trúc JSON
        return {"error": f"Lỗi phía máy chủ khi phân tích: {e}"}

# -------------------------------------------------------------------
# API ENDPOINT CỦA FLASK
# -------------------------------------------------------------------
@app.route('/analyze', methods=['POST'])
def analyze_career():
    """
    API endpoint này nhận mảng JSON và trả về một đối tượng JSON.
    """
    print("Đã nhận yêu cầu phân tích (JSON output mode)...")
    
    data = request.get_json() # data là một list
    if not data:
        return jsonify({"error": "Không có dữ liệu đầu vào"}), 400

    # analysis_result bây giờ là một dict (hoặc dict lỗi)
    analysis_result = get_ai_analysis(data)

    # Nếu có lỗi, trả về lỗi với mã 500
    if "error" in analysis_result:
         return jsonify(analysis_result), 500
         
    # Trả về đối tượng JSON {primary: [...], extra: [...]}
    print("...Phân tích xong. Trả về đối tượng JSON.")
    return jsonify(analysis_result)

# -------------------------------------------------------------------
# CHẠY MÁY CHỦ
# -------------------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True, port=5000)