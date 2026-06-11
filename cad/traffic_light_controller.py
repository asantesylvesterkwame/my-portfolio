"""4-Way Traffic Light Controller with Pedestrian Mode — enclosure model.

Generates a STEP (AP214, with colors) assembly of the finished product body.
All electronics (ESP32, breadboard, battery, transistors, wiring) live inside
the sealed base box; only user-facing features are exposed:

  - 4 corner poles with 3-aspect traffic light heads facing the intersection
  - Pedestrian request button (front face)
  - WALK / DON'T WALK pedestrian LEDs (front face)
  - Passive buzzer grille for visually impaired pedestrians (front face)
  - SPDT power switch slot (right side)
  - USB programming port opening for the ESP32 (rear)

Run:  python3 traffic_light_controller.py
Out:  traffic_light_controller.step  (import directly into OnShape)
"""

import cadquery as cq

# ---------------------------------------------------------------- parameters
BASE_W = 170.0      # base footprint (x and y)
BASE_H = 45.0       # base wall height
WALL = 3.0          # wall / floor thickness
LID_T = 4.0         # lid thickness

POLE_OFFSET = 60.0  # pole distance from center along x and y
POLE_D = 12.0       # pole diameter
POLE_H = 110.0      # pole height above lid
FLANGE_D = 22.0     # pole mounting flange

HEAD_W = 34.0       # traffic head width (across lights)
HEAD_D = 26.0       # traffic head depth
HEAD_H = 88.0       # traffic head height
LIGHT_PITCH = 26.0  # vertical spacing between lenses
LENS_D = 11.0       # visible lens diameter

BTN_D = 13.0        # pedestrian button cap diameter
PED_LED_D = 5.5     # pedestrian signal LED hole

LID_Z = BASE_H                 # top of base walls
POLE_TOP_Z = LID_Z + LID_T + POLE_H

# ---------------------------------------------------------------- base box
half = BASE_W / 2.0
front_y = -half                # front face (button, LEDs, buzzer)

base = (
    cq.Workplane("XY")
    .box(BASE_W, BASE_W, BASE_H, centered=(True, True, False))
    .faces(">Z")
    .shell(-WALL)              # hollow it: open top, 3 mm walls and floor
)

# pedestrian button hole + WALK/DON'T WALK LED holes on the front face
base = (
    base.faces("<Y")
    .workplane(centerOption="CenterOfBoundBox")
    .pushPoints([(0, -4)])                       # button, slightly below mid
    .hole(BTN_D + 1.0)
    .faces("<Y")
    .workplane(centerOption="CenterOfBoundBox")
    .pushPoints([(-14, 11), (14, 11)])           # ped signal LEDs above it
    .hole(PED_LED_D)
)

# buzzer grille: center hole + ring of 6 on the front face, right side
grille_pts = [(58, 0)]
import math
for i in range(6):
    a = math.radians(60 * i)
    grille_pts.append((58 + 8 * math.cos(a), 8 * math.sin(a)))
base = (
    base.faces("<Y")
    .workplane(centerOption="CenterOfBoundBox")
    .pushPoints(grille_pts)
    .hole(3.0)
)

# SPDT power switch slot on the right wall
base = (
    base.faces(">X")
    .workplane(centerOption="CenterOfBoundBox")
    .rect(13.0, 8.0)
    .cutThruAll()
)

# USB programming port on the rear wall, near the floor
base = (
    base.faces(">Y")
    .workplane(centerOption="CenterOfBoundBox")
    .center(0, -12)
    .rect(12.0, 7.0)
    .cutThruAll()
)

# ---------------------------------------------------------------- lid
lid = (
    cq.Workplane("XY", origin=(0, 0, LID_Z))
    .box(BASE_W, BASE_W, LID_T, centered=(True, True, False))
    .union(
        cq.Workplane("XY", origin=(0, 0, LID_Z - 3.0))
        .box(BASE_W - 2 * WALL - 0.4, BASE_W - 2 * WALL - 0.4, 3.0,
             centered=(True, True, False))
    )
)

# ---------------------------------------------------------------- pole
pole = (
    cq.Workplane("XY")
    .circle(FLANGE_D / 2).extrude(4.0)
    .faces(">Z").workplane()
    .circle(POLE_D / 2).extrude(POLE_H - 4.0)
    .faces(">Z").workplane()
    .circle(POLE_D / 2 + 2).extrude(3.0)        # cap ring under the head
)

# ------------------------------------------------------- traffic light head
# Built centered at origin with the lenses on the -Y face, then rotated so
# each head faces the center of the intersection.
head = (
    cq.Workplane("XY")
    .box(HEAD_W, HEAD_D, HEAD_H)
    .edges("|Y").fillet(3.0)
)
for dz in (LIGHT_PITCH, 0, -LIGHT_PITCH):
    head = (
        head.faces("<Y")
        .workplane(centerOption="CenterOfBoundBox")
        .center(0, dz)
        .hole(LENS_D + 1.5, 3.0)                # lens recess
        .faces("<Y")
        .workplane(centerOption="CenterOfBoundBox")
        .center(0, dz)
        .hole(8.5)                              # LED through-hole
    )

def lens(dz):
    """Domed lens insert sitting in one recess of the head."""
    return (
        cq.Workplane("XZ", origin=(0, -HEAD_D / 2 - 1.0, dz))
        .circle(LENS_D / 2)
        .extrude(-4.0)                          # back into the recess
    )

# ------------------------------------------------ small user-facing details
button_cap = (
    cq.Workplane("XZ", origin=(0, front_y, BASE_H / 2 - 4))
    .circle(BTN_D / 2).extrude(4.0)             # protrudes from front face
    .faces("<Y").edges().fillet(1.5)
)

def ped_led(x):
    return (
        cq.Workplane("XZ", origin=(x, front_y, BASE_H / 2 + 11))
        .circle(PED_LED_D / 2 - 0.3).extrude(3.0)
    )

switch_lever = (
    cq.Workplane("YZ", origin=(half, 0, BASE_H / 2))
    .rect(11.0, 6.0).extrude(1.0)
    .faces(">X").workplane()
    .center(-2.5, 0).circle(1.8).extrude(5.0)
)

# ---------------------------------------------------------------- assembly
GRAY = cq.Color(0.35, 0.37, 0.40)
DARK = cq.Color(0.12, 0.12, 0.13)
RED = cq.Color(0.85, 0.05, 0.05)
AMBER = cq.Color(0.95, 0.65, 0.05)
GREEN = cq.Color(0.05, 0.65, 0.15)

asm = cq.Assembly(name="traffic_light_controller")
asm.add(base, name="base", color=GRAY)
asm.add(lid, name="lid", color=DARK)
asm.add(button_cap, name="ped_button", color=RED)
asm.add(ped_led(-14), name="ped_led_dont_walk", color=RED)
asm.add(ped_led(14), name="ped_led_walk", color=GREEN)
asm.add(switch_lever, name="power_switch", color=DARK)

# heads face the intersection center: rotation of the -Y light face per corner
corners = {
    "ne": ((POLE_OFFSET, POLE_OFFSET), -45),
    "nw": ((-POLE_OFFSET, POLE_OFFSET), 45),
    "sw": ((-POLE_OFFSET, -POLE_OFFSET), 135),
    "se": ((POLE_OFFSET, -POLE_OFFSET), -135),
}
head_center_z = POLE_TOP_Z + HEAD_H / 2 - 6.0   # 6 mm overlap onto the pole

for tag, ((px, py), rot) in corners.items():
    asm.add(
        pole, name=f"pole_{tag}", color=DARK,
        loc=cq.Location(cq.Vector(px, py, LID_Z + LID_T)),
    )
    head_loc = cq.Location(cq.Vector(px, py, head_center_z), cq.Vector(0, 0, 1), rot)
    asm.add(head, name=f"head_{tag}", color=DARK, loc=head_loc)
    for dz, color, lens_name in (
        (LIGHT_PITCH, RED, "red"),
        (0, AMBER, "yellow"),
        (-LIGHT_PITCH, GREEN, "green"),
    ):
        asm.add(lens(dz), name=f"lens_{tag}_{lens_name}", color=color, loc=head_loc)

asm.export("traffic_light_controller.step")
print("wrote traffic_light_controller.step")

# line-art preview of the whole model
compound = asm.toCompound()
cq.exporters.export(
    cq.Workplane(obj=compound), "traffic_light_controller_preview.svg",
    opt={"projectionDir": (-1.5, 2.0, -1.2), "width": 900, "height": 700,
         "marginLeft": 40, "marginTop": 40, "showAxes": False,
         "showHidden": False},
)
print("wrote traffic_light_controller_preview.svg")
