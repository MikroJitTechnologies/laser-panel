# Laser test kit

ชุดไฟล์ทดสอบเครื่องเลเซอร์ ใครก็เอาไปใช้ได้
A free laser test sheet for hobby and workshop machines.

> **ยังไม่เคยยิงจริง** ค่าทุกค่าเป็นจุดเริ่มต้นโดยประมาณ
> **Never burned on a real machine.** All settings are untested starting points.

![A4 test sheet](images/test-a4.png)

## เลือกไฟล์ / Pick a file

อยู่ใน [`laser-test/files/`](laser-test/files). ชื่อไฟล์คือ `เครื่อง-ขนาด` / named `laser-size`.

| เครื่อง / Machine | โปรแกรม / Software | ไฟล์ / File |
|---|---|---|
| CO2 (Ruida ฯลฯ) | LightBurn | `co2-a4.lbrn`, `co2-mini.lbrn` |
| CO2 | RDWorks และอื่นๆ | `co2-*.dxf` (ตั้งค่าเอง / set values yourself) |
| ไดโอด GRBL / diode | LightBurn | `diode-a4.lbrn`, `diode-mini.lbrn` |
| ไดโอด GRBL / diode | LaserGRBL, UGS | `diode-*.gcode` (เปิด `$32=1` ก่อน) |
| อื่นๆ / anything else | ที่เปิด SVG ได้ | `*.svg` (ตั้งค่าเอง / set values yourself) |

| ขนาด / Size | พื้นที่ทำงานที่ต้องมี / Needs | เวลา G-code ไดโอดโดยประมาณ |
|---|---|---|
| `a4` | 285 x 200 mm | ~30 นาที |
| `mini` | 100 x 100 mm | ~10 นาที |

**แยกตามวัสดุ / By material:** แผ่น 100 x 100 มม. สำเร็จรูป 22 ชุดใน [`laser-test/files/materials/`](laser-test/files/materials) ดูช่วงค่าที่ [MATERIALS.md](laser-test/MATERIALS.md)
วิธีหาค่าสองรอบ / Two-stage method: [METHOD.md](laser-test/METHOD.md) · วัสดุห้ามยิง / Never burn: [SAFETY.md](SAFETY.md)

รองรับเครื่อง CO2 และไดโอดเป็นหลัก ไฟเบอร์เลเซอร์และเครื่องระบบปิดบางรุ่นอาจใช้ไม่ได้ หรือต้องตั้งค่าเองทั้งหมด
Made for CO2 and diode lasers. Fiber lasers and closed-software machines may not work, or need every value set by hand.

วิธีใช้และการปรับค่า / How to use: [laser-test/README.md](laser-test/README.md)

## ความปลอดภัย / Safety

- เฝ้าเครื่องตลอด มีถังดับเพลิงใกล้มือ / Never leave it running; keep an extinguisher close.
- ใส่แว่นกันเลเซอร์ที่ตรงกับความยาวคลื่น โดยเฉพาะเครื่องไดโอดแบบเปิด / Wear eyewear rated for your wavelength.
- เปิดระบบดูดควัน / Use fume extraction.
- ห้ามยิง PVC ไวนิล โพลีคาร์บอเนต หรือวัสดุที่ไม่รู้ส่วนประกอบ / Never burn PVC, vinyl, polycarbonate or unknown material.

## License

[MIT](LICENSE). ชื่อ MikroJit ไม่รวมอยู่ในสัญญานี้ / The MikroJit name is not covered.
