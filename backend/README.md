# ผู้ช่วยค้นข้อมูล กฟผ.

เว็บ FastAPI ค้นหลักฐานใน EGAT_Cleaned_Data.zip ที่อยู่ข้าง chatbot.py โดยอ่าน CSV ที่ระบุชื่อไว้สี่ไฟล์จาก data/ ใน ZIP โดยตรง รวม 1,576 รายการ ไม่เปิดไฟล์ใน review/ และไม่รันสคริปต์ที่แนบใน ZIP

คำถามเข้าผ่าน POST /api/chat ระบบค้นข้อความใกล้เคียง ส่งผลให้ Gemini และเปิดเครื่องมือ search_egat สำหรับค้นเพิ่มเติม จากนั้นให้โมเดลเลือกรายการและข้อความอ้างอิง เซิร์ฟเวอร์ตรวจว่าข้อความปรากฏในรายการจริงก่อนแสดง พร้อมชื่อ CSV และ source_row กรณีข้อมูลตารางแสดงทั้งรายการเพื่อคงหน่วยและหมายเหตุ หากไม่มีหลักฐานให้แจ้งว่าไม่พบข้อมูล ระบบไม่ได้เปิดเครื่องมือค้นเว็บหรือคำนวณค่าใหม่

## เปิดใช้บน Windows

ติดตั้ง Python 3.12 แล้วรันจากรากของ repository

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

กำหนด GEMINI_API_KEY และ GEMINI_MODEL ในไฟล์ backend/.envหรือ environment ของบริการ จากนั้นเปิด http://127.0.0.1:8000/ ตัวอย่างคำถาม “ในข้อมูลฉลากเบอร์ 5 ใช้ค่าไฟกี่บาทต่อหน่วย”

## Deploy

ตั้ง working directory ของบริการ ASGI เป็น backend/ ติดตั้ง requirements.txt และกำหนดคีย์ผ่าน secret settings ของโฮสต์ ใช้ HTTPS ตั้ง COOKIE_SECURE=1 และรัน uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1 เปิดพอร์ตตามที่โฮสต์กำหนด ฐานประวัติ runtime/egat-archive.sqlite3 ต้องอยู่บนพื้นที่ถาวรที่เขียนได้ ประวัติแยกตามคุกกี้เบราว์เซอร์ ปุ่มเริ่มแชทใหม่ล้างประวัติเซสชันปัจจุบัน เมื่อเปลี่ยน ZIP ให้รีสตาร์ตบริการเพื่อสร้างดัชนีใหม่

