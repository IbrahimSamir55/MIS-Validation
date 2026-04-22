from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
import zxingcpp as zxing
import requests

app = Flask(__name__)
CORS(app)

@app.route('/validate', methods=['POST'])
def validate_student():
    # 1. بنستلم الصورة ورقم الجلوس من الأنجولار
    if 'file' not in request.files or 'seatNumber' not in request.form:
        return jsonify({"status": False, "message": "بيانات ناقصة"}), 400

    file = request.files['file']
    seat_number = request.form['seatNumber']

    # 2. قراءة الصورة واستخراج الـ QR
    file_bytes = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    results = zxing.read_barcodes(gray)

    if not results:
        return jsonify({"status": False, "message": "لم يتم العثور على QR Code"}), 200

    url = results[0].text

    # 3. فحص الرابط وسحب الداتا والمقارنة برقم الجلوس
    if "tanta.edu.eg" in url or "193.227.17.23" in url:
        try:
            res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
            if res.status_code == 200:
                # 4. اللحظة الحاسمة: هل رقم الجلوس موجود في موقع الجامعة؟
                if seat_number in res.text:
                    return jsonify({"status": True, "message": "تمت المطابقة بنجاح! يلا اقبل"})
                else:
                    return jsonify({"status": False, "message": "رقم الجلوس غير متطابق مع الكارنيه"})
            else:
                return jsonify({"status": False, "message": "موقع الجامعة واقع حالياً"})
        except Exception:
            return jsonify({"status": False, "message": "فشل الاتصال برابط الكارنيه"})
    else:
        return jsonify({"status": False, "message": "الكارنيه مزيف (الرابط غريب)"})

if __name__ == '__main__':
    app.run(port=5000)