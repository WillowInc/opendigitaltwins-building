"""Renders Samples/Images/HVACSnorkelExhaust-Example1.png.

A laboratory snorkel that has its own exhaust valve. The HVAC Pressurization Zone
is fed by a Supply VAV Airflow Control Valve and feeds two exhaust paths: a General
Exhaust VAV Airflow Control Valve directly, and a Snorkel Exhaust, which in turn
feeds its own Fume Exhaust VAV Airflow Control Valve. Both valves feed the Exhaust
Fan. The picture exists to make one rule: the snorkel is a twin of its own between
the zone and its valve, and the airflow and damper points belong to the valve, so
the snorkel itself carries only its fixed design airflow.

    python Samples/Images/Source/HVACSnorkelExhaust-Example1.py

Pass a path to render somewhere else, for example a preview that leaves the
committed image alone:

    python Samples/Images/Source/HVACSnorkelExhaust-Example1.py preview.png

Requires Pillow. Uses Segoe UI when available, otherwise DejaVu Sans.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor; drawn at 2x, downscaled at the end
W, H = 2560, 840  # canvas in pixels; widen or heighten to fit, then move the legend

# Model colours. These match the legend in every Samples diagram, so do not change them.
SPACE = (123, 0, 255)
ASSET = (16, 210, 150)
CAPABILITY = (58, 68, 160)
COLLECTION = (27, 31, 79)
AGENT = (200, 170, 140)
DOCUMENT = (255, 45, 106)
EVENT = (140, 0, 48)
BUILDING_COMPONENT = (10, 107, 76)
LINE = (160, 160, 160)
TEXT = (30, 30, 30)
LEGEND = [
    ("Space", SPACE),
    ("Asset", ASSET),
    ("Capability", CAPABILITY),
    ("Agent", AGENT),
    ("Document", DOCUMENT),
    ("Event", EVENT),
    ("Collection", COLLECTION),
    ("Building\nComponent", BUILDING_COMPONENT),
]

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = os.path.splitext(os.path.basename(__file__))[0]
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", NAME + ".png")


def font(size, bold=False):
    names = ["segoeuib.ttf", "DejaVuSans-Bold.ttf"] if bold else ["segoeui.ttf", "DejaVuSans.ttf"]
    dirs = ["C:/Windows/Fonts", os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts"),
            "/usr/share/fonts/truetype/dejavu", ""]
    for name in names:
        for d in dirs:
            try:
                return ImageFont.truetype(os.path.join(d, name), size * S)
            except OSError:
                pass
    return ImageFont.load_default()


BOX_FONT = font(19)
LABEL_FONT = font(15)
CALLOUT_FONT = font(15, bold=True)
LEGEND_FONT = font(22)
LEGEND_TITLE = font(24, bold=True)

img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)


def s(*v):
    return [x * S for x in v]


# --- primitives ----------------------------------------------------------------

def box(cx, cy, text, color, w=200, h=96):
    """A twin. Returns its edges (l, r, t, b) and centre (cx, cy) for the helpers below."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    tb = d.multiline_textbbox((0, 0), text, font=BOX_FONT, align="center", spacing=3 * S)
    tw, th = (tb[2] - tb[0]) / S, (tb[3] - tb[1]) / S
    if tw > w - 28 or th > h - 24:
        print("WARNING: text too big for its box, pass a larger w= or h=: %r (text %dx%d, box %dx%d)"
              % (text, tw, th, w, h))
    d.rounded_rectangle(s(x0, y0, x1, y1), radius=18 * S, fill="white", outline=color, width=6 * S)
    d.multiline_text(s(cx, cy), text, font=BOX_FONT, fill=TEXT, anchor="mm", align="center", spacing=3 * S)
    return dict(l=x0, r=x1, t=y0, b=y1, cx=cx, cy=cy)


def line(*pts):
    d.line(s(*pts), fill=LINE, width=2 * S, joint="curve")


def arrow(x0, y0, x1, y1):
    """Arrowhead at (x1, y1). The head sits on the TARGET of the relationship."""
    line(x0, y0, x1, y1)
    a = math.atan2(y1 - y0, x1 - x0)
    L, w = 13, 6
    p1 = (x1 - L * math.cos(a) + w * math.sin(a), y1 - L * math.sin(a) - w * math.cos(a))
    p2 = (x1 - L * math.cos(a) - w * math.sin(a), y1 - L * math.sin(a) + w * math.cos(a))
    d.polygon(s(x1, y1, *p1, *p2), fill=LINE)


def label(x, y, text, anchor="mm"):
    d.multiline_text(s(x, y), text, font=LABEL_FONT, fill=TEXT, anchor=anchor, align="center", spacing=4 * S)


def callout(x, y, n):
    """Numbered black dot. Number n is explained by item n under the image in the .md."""
    r = 14
    d.ellipse(s(x - r, y - r, x + r, y + r), fill="black")
    d.text(s(x, y), str(n), font=CALLOUT_FONT, fill="white", anchor="mm")


# --- relationship helpers --------------------------------------------------------
# In every helper the first argument is the SOURCE of the relationship ("source
# <relationship> target") and the arrowhead lands on the target. Keep only the
# helpers the diagram uses.

def related_side(source, target, text, num=None):
    """source (beside) <text> target: horizontal arrow into target's near edge."""
    if source["cx"] > target["cx"]:
        arrow(source["l"], source["cy"], target["r"] + 2, target["cy"])
        mx = (source["l"] + target["r"]) / 2
    else:
        arrow(source["r"], source["cy"], target["l"] - 2, target["cy"])
        mx = (source["r"] + target["l"]) / 2
    label(mx, target["cy"] - 14, text)
    if num:
        callout(mx, target["cy"] + 24, num)


def related_up(sources, target, text, bus_y=None, num=None):
    """sources (below) <text> target (above): verticals up to a bus, one arrow into target.

    bus_y is the height of the horizontal bus joining several sources; it defaults to
    midway between them and the target.
    """
    if bus_y is None:
        bus_y = (sources[0]["t"] + target["b"]) / 2
    for c in sources:
        line(c["cx"], c["t"], c["cx"], bus_y)
    if len(sources) > 1:
        line(sources[0]["cx"], bus_y, sources[-1]["cx"], bus_y)
    arrow(target["cx"], bus_y, target["cx"], target["b"] + 2)
    my = (sources[0]["t"] + target["b"]) / 2
    label(target["cx"] - 16, my, text, anchor="rm")
    if num:
        callout(target["cx"] + 28, my, num)


def related_down(sources, target, text, bus_y=None, num=None):
    """sources (above) <text> target (below): verticals down to a bus, one arrow into target.

    bus_y is the height of the horizontal bus joining several sources; it defaults to
    midway between them and the target.
    """
    if bus_y is None:
        bus_y = (sources[0]["b"] + target["t"]) / 2
    for c in sources:
        line(c["cx"], c["b"], c["cx"], bus_y)
    if len(sources) > 1:
        line(sources[0]["cx"], bus_y, sources[-1]["cx"], bus_y)
    arrow(target["cx"], bus_y, target["cx"], target["t"] - 2)
    my = (sources[0]["b"] + target["t"]) / 2
    label(target["cx"] - 16, my, text, anchor="rm")
    if num:
        callout(target["cx"] + 28, my, num)


def capabilities_of(target, caps, side="right", num=None):
    """caps are boxes stacked on `side` ('left'/'right') of target; bracket and one arrow into target."""
    if side == "left":
        bx = caps[0]["r"] + 32
        for c in caps:
            line(c["r"], c["cy"], bx, c["cy"])
        line(bx, caps[0]["cy"], bx, caps[-1]["cy"])
        arrow(bx, target["cy"], target["l"] - 2, target["cy"])
        label((bx + target["l"]) / 2, target["cy"] - 14, "isCapabilityOf")
        if num:
            callout(target["l"] - 32, target["t"] + 8, num)
    else:
        bx = caps[0]["l"] - 32
        for c in caps:
            line(c["l"], c["cy"], bx, c["cy"])
        line(bx, caps[0]["cy"], bx, caps[-1]["cy"])
        arrow(bx, target["cy"], target["r"] + 2, target["cy"])
        label((bx + target["r"]) / 2, target["cy"] - 14, "isCapabilityOf")
        if num:
            callout(target["r"] + 32, target["t"] + 8, num)


def legend(x0, y0=40):
    """The Model legend, 300 wide and 480 tall. Put it at the right edge, clear of every box."""
    x1, y1 = x0 + 300, y0 + 480
    d.rounded_rectangle(s(x0, y0, x1, y1), radius=16 * S, outline=(215, 215, 215), width=2 * S)
    tw = d.textlength("Model", font=LEGEND_TITLE) / S
    tx = (x0 + x1) / 2
    d.rectangle(s(tx - tw / 2 - 22, y0 - 4, tx + tw / 2 + 22, y0 + 4), fill="white")
    d.text(s(tx, y0), "Model", font=LEGEND_TITLE, fill="black", anchor="mm")
    y = y0 + 58
    for name, color in LEGEND:
        d.ellipse(s(x0 + 50 - 13, y - 13, x0 + 50 + 13, y + 13), fill=color)
        if "\n" in name:
            d.multiline_text(s(x0 + 76, y - 15), name, font=LEGEND_FONT, fill="black", anchor="la", spacing=10 * S)
        else:
            d.text(s(x0 + 76, y), name, font=LEGEND_FONT, fill="black", anchor="lm")
        y += 52


# --- the diagram -----------------------------------------------------------------
# Air moves left to right along the middle row: supply valve, zone, snorkel, the
# snorkel's fume exhaust valve, exhaust fan. Every isFedBy arrowhead sits on the
# twin doing the feeding, so the arrows point right to left.

ROW = 400


def fed_by_side(source, target, substance, num=None):
    """source isFedBy target, side by side: name above the line, substance below it."""
    arrow(source["l"], source["cy"], target["r"] + 2, target["cy"])
    mx = (source["l"] + target["r"]) / 2
    label(mx, target["cy"] - 14, "isFedBy")
    label(mx, target["cy"] + 16, "(substance: %s)" % substance)
    if num:
        callout(mx, target["cy"] + 50, num)


def capabilities_above(target, caps, num=None):
    """caps sit in a row above target; one bus and one isCapabilityOf arrow down into it."""
    bus_y = (caps[0]["b"] + target["t"]) / 2
    for c in caps:
        line(c["cx"], c["b"], c["cx"], bus_y)
    line(caps[0]["cx"], bus_y, caps[-1]["cx"], bus_y)
    arrow(target["cx"], bus_y, target["cx"], target["t"] - 2)
    label(target["cx"] - 14, (bus_y + target["t"]) / 2, "isCapabilityOf", anchor="rm")
    if num:
        callout(target["cx"] + 28, (bus_y + target["t"]) / 2, num)


supply = box(170, ROW, "Supply VAV Airflow\nControl Valve", ASSET, w=240)
zone = box(640, ROW, "HVAC Pressurization\nZone", SPACE, w=240)
snorkel = box(1110, ROW, "Snorkel Exhaust", ASSET, w=240)
fume_valve = box(1580, ROW, "Fume Exhaust VAV\nAirflow Control Valve", ASSET, w=240)
fan = box(2050, ROW, "Exhaust Fan", ASSET, w=240)

room = box(640, 110, "Room", SPACE, w=240)
related_up([zone], room, "isPartOf")

fed_by_side(zone, supply, "SupplyAir")
fed_by_side(snorkel, zone, "ExhaustAir", num=1)
fed_by_side(fume_valve, snorkel, "ExhaustAir", num=2)
fed_by_side(fan, fume_valve, "ExhaustAir")

# the valve, not the snorkel, carries the airflow and damper points
capabilities_above(fume_valve, [box(1455, 110, "Air Flow Sensor", CAPABILITY, w=220),
                                box(1705, 110, "Damper Position\nActuator", CAPABILITY, w=220)], num=3)

# the snorkel's fixed flow is a property of the snorkel, not a point
label(snorkel["cx"], snorkel["b"] + 34, "designMinAirflow = designMaxAirflow\n(fixed exhaust airflow)")
callout(snorkel["cx"], snorkel["b"] + 84, 4)

# the room's general exhaust valve is fed by the zone directly and feeds the same fan
general = box(1110, 700, "General Exhaust VAV\nAirflow Control Valve", ASSET, w=240)
line(general["l"], general["cy"], zone["cx"], general["cy"])
arrow(zone["cx"], general["cy"], zone["cx"], zone["b"] + 2)
label((general["l"] + zone["cx"]) / 2, general["cy"] - 14, "isFedBy")
label((general["l"] + zone["cx"]) / 2, general["cy"] + 16, "(substance: ExhaustAir)")
callout((general["l"] + zone["cx"]) / 2, general["cy"] + 50, 5)
line(fan["cx"], fan["b"], fan["cx"], general["cy"])
arrow(fan["cx"], general["cy"], general["r"] + 2, general["cy"])
label((fan["cx"] + general["r"]) / 2, general["cy"] - 14, "isFedBy")
label((fan["cx"] + general["r"]) / 2, general["cy"] + 16, "(substance: ExhaustAir)")

legend(W - 320)

if "<Say in two to five" in (__doc__ or ""):
    print("WARNING: the docstring is still the template's. Say what this diagram shows.")

out = img.resize((W, H), Image.LANCZOS)
out.save(os.path.abspath(OUT), optimize=True)
print("wrote", os.path.abspath(OUT))
