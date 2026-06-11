# Traffic Light Controller with Pedestrian Mode — Enclosure CAD

3D model of the finished product body for the 4-way traffic intersection
controller. All internal electronics (ESP32 dev module, breadboard,
transistors, resistors, Li-Ion battery and wiring) are hidden inside the
sealed base enclosure — only user-facing features are exposed.

## Files

| File | Purpose |
| --- | --- |
| `traffic_light_controller.step` | Import this into OnShape (STEP AP214, colored assembly) |
| `traffic_light_controller.py` | Parametric CadQuery source — edit dimensions and regenerate |
| `preview.png` | Line-art preview of the model |

## Importing into OnShape

OnShape imports STEP (.step/.stp), Parasolid (.x_t) and IGES natively.
In OnShape: **Create > Import**, choose `traffic_light_controller.step`,
and it opens as a Part Studio / assembly with part colors preserved.

## Model features

- **Base enclosure** (170 × 170 × 45 mm, 3 mm walls) with a lid — houses all electronics
- **4 corner poles** (110 mm) each carrying a **3-aspect traffic light head**
  (red / yellow / green lenses) facing the intersection center
- **Pedestrian request button** (red cap) on the front face
- **WALK / DON'T WALK pedestrian signal LEDs** above the button
- **Passive buzzer grille** (7-hole pattern) on the front face for the
  visually-impaired audio aid
- **SPDT power switch** slot on the right wall
- **USB port opening** on the rear wall for programming the ESP32

## Regenerating

```bash
pip install cadquery
python3 traffic_light_controller.py
```

All dimensions are parameters at the top of the script.
