# วิธีทดสอบตามหลักวิศวกรรม / Test method

ไม่มีค่าเดียวที่ใช้ได้กับทุกวัสดุ ให้หาค่าจากการทดลองสองรอบ
No setting fits every material: find yours in two runs.

## หลักที่ใช้ / Model

- พลังงานต่อความยาว (ตัด) `E = P / v` (J/mm), P = วัตต์ที่ใช้จริง, v = mm/s
- พลังงานต่อพื้นที่ (แกะ) `E = P / (v x ระยะเส้น)` (J/mm²)
- สคริปต์ปรับความเร็วตามกำลังเครื่อง (`v ∝ W`) และความเร็วตัดตามความหนา (`v ∝ 1/t`)

สองข้อหลังเป็นการประมาณเชิงเส้น ความหนาแน่น ความชื้น กาว สี เลนส์ โฟกัส และลมเป่าทำให้ค่าจริงต่างออกไป จึงต้องทดสอบเสมอ
These are first-order estimates only. Density, moisture, glue, colour, lens, focus and air assist all shift the result.

## ขั้นตอน / Procedure

1. ยืนยันชนิดวัสดุจากผู้ขายหรือ SDS ถ้าไม่รู้ **ห้ามยิง** / Identify the material; if unsure, do not burn it.
2. วัดความหนาด้วยเวอร์เนียร์ โฟกัสเครื่อง / Measure thickness, focus.
3. รอบหยาบ / Coarse:
   `python3 lasertest.py --laser diode --preset plywood --watt 20 --thickness 4 --out coarse`
4. เลือกช่องที่ดีที่สุด แล้วรอบละเอียด / Pick the best cells, then fine:
   `python3 lasertest.py --laser diode --preset plywood --thickness 4 --stage fine --best-engrave 100,40 --best-cut 6,85 --out fine`
5. ทำซ้ำ 2-3 ครั้งเพื่อยืนยันว่าตัดขาดสม่ำเสมอ แล้วจดลง `results.csv` / Repeat to confirm, then record.

ถ้าไม่มีช่องใดตัดขาด ให้ลดความเร็ว หรือเพิ่มจำนวนรอบ (passes) ในโปรแกรม
If nothing cuts through, slow down or add passes. If everything burns, speed up or lower power.

วัสดุที่ไม่อยู่ในรายการ: เลือก preset ที่ใกล้เคียงที่สุด (เมื่อยืนยันแล้วว่าปลอดภัย) และเริ่มจากกำลังต่ำ
