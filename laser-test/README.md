# แผ่นทดสอบเลเซอร์ / Laser test sheet

## ค่าในไฟล์สำเร็จรูป / Built-in values (ยังไม่ทดสอบ / untested)

| | CO2 (~60 W, อะคริลิค 6 มม.) | ไดโอด / diode (~10 W, ไม้ 3 มม.) |
|---|---|---|
| แกะ / engrave | 200-500 mm/s, 10-22% | 25-100 mm/s, 20-65% |
| ตัด / cut | 6-14 mm/s, 50-70% | 2-6 mm/s, 70-100% |
| ร่องพอดี / fit slots | 6 mm | 3 mm |

กำลังวัตต์หรือวัสดุต่างจากนี้ ให้ปรับค่าก่อน เริ่มจากกำลังต่ำ
Different wattage or material: adjust first, and start low. Blue diode lasers cannot cut clear acrylic.

## วิธีใช้ / Steps

1. เลือกไฟล์จาก `files/` แล้ววางวัสดุให้เรียบ โฟกัสเครื่อง
2. ตรวจค่าในโปรแกรมก่อนกดเริ่มทุกครั้ง / Check the settings before pressing Start.
3. **G-code:** ต้องตั้ง `$32=1` (laser mode) ถ้า `$30` ไม่ใช่ 1000 ให้สร้างไฟล์ใหม่ด้วย `--s-max` ตั้งจุด 0,0 ที่มุมซ้ายล่างของแผ่น แล้วรัน `*-frame.gcode` (ปิดเลเซอร์) เพื่อเช็กตำแหน่ง
4. อ่านผล: **A** ช่องแกะที่คมและไม่ไหม้, **B** วงที่ขาดด้วยกำลังต่ำสุด, **C** ระยะเส้น (เฉพาะ a4), **D** เส้นและตัวอักษร, **E** ร่องพอดี
5. โซน E ตัดด้วยค่าช่องกลางของโซน B ถ้าไม่ขาด ให้เปลี่ยนค่าเลเยอร์นั้นแล้วรันใหม่
6. kerf โดยประมาณ = ขนาดสี่เหลี่ยมในแบบ (20 หรือ 12) - ขนาดที่วัดได้
7. จดลง `results.csv`

Read the result: A crisp engraving without scorching, B the lowest power that cuts through, E the slot that fits. Write it down in `results.csv`.

## สร้างแผ่นของคุณเอง / Make your own

ใช้แค่ Python 3.8+ ไม่ต้องติดตั้งอะไรเพิ่ม / Python only, no extra packages.

```bash
python3 lasertest.py --laser diode --size mini --material "PLYWOOD 3MM" \
  --thickness 3 --cut-speeds 3,5,7 --cut-powers 60,80,100 --out my/plywood
```

ได้ SVG, DXF, LBRN (และ G-code สำหรับ diode) ตัวเลขบนแผ่นตรงกับค่าที่ใส่ ค่าในตัวอย่างไม่ใช่ค่าแนะนำ ดูตัวเลือกทั้งหมดด้วย `-h`

ดูเพิ่ม / See also: [METHOD.md](METHOD.md), [MATERIALS.md](MATERIALS.md), [SAFETY](../SAFETY.md). `--list` แสดงชื่อวัสดุ
