"""Builds the RoomRight GHSCC.211 presentation with python-pptx.

Run:  python3 presentation/build_deck.py
Out:  presentation/RoomRight_GHSCC211.pptx

Design: "Lancaster Keycard" theme (custom, from the theme factory skill) and the "Window Census"
artwork (canvas design skill, see design/). Every diagram is native PowerPoint shapes, so it stays editable.
The speaker notes come from script_text.py, the same text as the printed script.
Replace [Group member names] on slides 1 and 16.
"""
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from script_text import SLIDES as SCRIPT  # noqa: E402

ASSETS = HERE / "assets"
OUT = HERE / "RoomRight_GHSCC211.pptx"

# ---- Lancaster Keycard theme ----
RED = "B5121B"       # Lancaster red: the dominant colour
DEEP = "7A0C12"      # pressed red, for emphasis on light tints
INK = "1C1A1F"       # ink: text and dark slides
GREY = "55535C"      # secondary text
MID = "8C8A94"       # captions, quiet lines
CONCRETE = "EFEEF1"  # hostel walls: card fill
TINT = "FBE9EA"      # red tint
WHITE = "FFFFFF"
AMBER = "F2B33D"     # reserved, held, demo: used sparingly
GREEN = "2E7D4F"     # success
HEAD, BODY, MONO = "Cambria", "Calibri", "Courier New"
W, H, M = 13.333, 7.5, 0.6
ART_H = W * 805 / 3840   # facade artwork height at full slide width
NAMES = "[Group member names]"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
count = 0


def rgb(h):
    return RGBColor.from_string(h)


# ---------- text ----------
def _bullet(p):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Emu(Inches(0.25))))
    pPr.set("indent", str(-Emu(Inches(0.22))))
    etree.SubElement(pPr, qn("a:buChar")).set("char", "•")


def fill_frame(tf, text, size=14, color=INK, bold=False, italic=False, font=BODY, align=PP_ALIGN.LEFT,
               anchor=MSO_ANCHOR.TOP, bullets=False, space_after=0, margin=0.0, spacing=None):
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    lines = text if isinstance(text, list) else str(text).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space_after:
            p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        f = r.font
        f.size, f.bold, f.italic, f.name = Pt(size), bold, italic, font
        f.color.rgb = rgb(color)
        if spacing is not None:
            r._r.get_or_add_rPr().set("spc", str(int(spacing * 100)))
        if bullets:
            _bullet(p)


def txt(s, text, x, y, w, h, name=None, **o):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    fill_frame(box.text_frame, text, **o)
    return box


def bullets(items, size=14, color=INK, space=7):
    return dict(text=items, bullets=True, size=size, color=color, space_after=space)


# ---------- shapes ----------
def shape(s, kind, x, y, w, h, fill=None, line=None, line_w=1.0, radius=None, name=None, dash=None):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(line_w)
        if dash:
            sh.line.dash_style = dash
    else:
        sh.line.fill.background()
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, radius / min(w, h))
    if name:
        sh.name = name
    return sh


def label_shape(s, kind, text, x, y, w, h, fill, fg, size=14, bold=True, line=None, line_w=1.0, radius=None,
                name=None, font=BODY, margin=0.03):
    sh = shape(s, kind, x, y, w, h, fill=fill, line=line or fill, line_w=line_w, radius=radius, name=name)
    fill_frame(sh.text_frame, text, size=size, color=fg, bold=bold, font=font, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE, margin=margin)
    return sh


def card(s, x, y, w, h, name, fill=CONCRETE):
    return shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=fill, radius=0.14, name=name)


def badge(s, icon, x, y, d, name, bg=RED):
    shape(s, MSO_SHAPE.OVAL, x, y, d, d, fill=bg, name=name + " circle")
    p = d * 0.26
    pic = s.shapes.add_picture(str(ASSETS / "icons" / (icon + ".png")), Inches(x + p), Inches(y + p), Inches(d - 2 * p), Inches(d - 2 * p))
    pic.name = name + " icon"


def arrow(s, x1, y1, x2, y2, color=GREY, width=1.25, dash=None, end="triangle", begin=None, name="Connector"):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.name = name
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = dash
    ln = c.line._get_or_add_ln()
    if begin:
        etree.SubElement(ln, qn("a:headEnd")).set("type", begin)
    if end:
        etree.SubElement(ln, qn("a:tailEnd")).set("type", end)
    return c


def label(s, text, x, y, w, size=11, color=GREY, align=PP_ALIGN.CENTER, italic=False, bold=False, h=0.3, font=BODY):
    return txt(s, text, x, y, w, h, size=size, color=color, align=align, italic=italic, bold=bold, anchor=MSO_ANCHOR.MIDDLE, font=font)


def picture(s, file, x, y, w=None, h=None, name=None, border=None):
    pic = s.shapes.add_picture(str(ASSETS / file), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
    if name:
        pic.name = name
    if border:
        pic.line.color.rgb = rgb(border)
        pic.line.width = Pt(1)
    return pic


# ---------- slide frames ----------
def transition(s, kind="fade", speed="med", **attrs):
    """Sets the slide transition (fade for most slides, push for the quiz answer)."""
    sld = s._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = etree.Element(qn("p:transition"))
    tr.set("spd", speed)
    el = etree.SubElement(tr, qn("p:" + kind))
    for k, v in attrs.items():
        el.set(k, v)
    anchor = sld.find(qn("p:clrMapOvr"))
    (anchor if anchor is not None else sld.find(qn("p:cSld"))).addnext(tr)


def background(s, color):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(color)


def speaker_notes(s, n):
    sc = SCRIPT[n - 1]
    m, sec = divmod(sc["time"], 60)
    t = f"{m}:{sec:02d}" if m else f"{sec} seconds"
    s.notes_slide.notes_text_frame.text = f"Part {sc['part']} · about {t}\n\nSAY:\n{sc['say']}\n\nDO:\n{sc['do']}"


def new_slide(bg=WHITE):
    global count
    count += 1
    s = prs.slides.add_slide(BLANK)
    background(s, bg)
    transition(s, "fade")
    speaker_notes(s, count)
    return s


def content_slide(eyebrow, title, dark=False):
    s = new_slide(INK if dark else WHITE)
    fg = WHITE if dark else INK
    txt(s, eyebrow.upper(), M, 0.42, 9, 0.3, name="Eyebrow", size=12, bold=True, font=MONO, color=AMBER if dark else RED, spacing=1.5)
    txt(s, title, M, 0.72, 12.1, 0.75, name="Title", size=30, bold=True, font=HEAD, color=fg, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, "ROOMRIGHT · GHSCC.211", M, 7.0, 6, 0.3, size=9, font=MONO, color=MID, spacing=1, name="Footer")
    txt(s, f"{count:02d}", 12.2, 7.0, 0.55, 0.3, size=9, font=MONO, color=MID, align=PP_ALIGN.RIGHT, name="Slide number")
    return s


# ================= 1. Title =================
s = new_slide(RED)
txt(s, "GHSCC.211 SOFTWARE DESIGN · GROUP PROJECT", M, 0.55, 8, 0.3, size=12, bold=True, font=MONO, color=WHITE, spacing=1.5)
txt(s, "RoomRight", M, 0.95, 8, 1.2, name="Title", size=66, bold=True, font=HEAD, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "Your exact bed, locked in.", M, 2.15, 8, 0.6, size=26, italic=True, font=HEAD, color=TINT)
txt(s, NAMES, 8.6, 0.55, 4.13, 0.35, size=14, bold=True, color=WHITE, align=PP_ALIGN.RIGHT, name="Group names")
txt(s, "Lancaster University Ghana · 8 December 2026", 7.6, 0.92, 5.13, 0.35, size=12, color=TINT, align=PP_ALIGN.RIGHT)
picture(s, "facade_free.png", 0, H - ART_H, w=W, name="Window Census: 87 windows, one per bed")

# ================= 2. Meet Ama =================
s = content_slide("Criterion 0 · Problem definition", "Meet Ama. She needs one of 87 beds.")
card(s, M, 1.75, 4.3, 4.95, "Persona card", fill=INK)
txt(s, "PERSONA", M + 0.35, 2.0, 2.5, 0.3, size=11, bold=True, font=MONO, color=AMBER, spacing=2)
badge(s, "FaUserGraduate", M + 3.25, 1.95, 0.75, "Ama", bg=RED)
txt(s, "Ama", M + 0.35, 2.4, 3, 0.8, size=44, bold=True, font=HEAD, color=WHITE)
facts = [("STATUS", "Fresher, just admitted"), ("ID", "TAGL2026001"), ("WANTS", "A bed in Maria"), ("HAS", "GH₵ 20,000 and a deadline")]
for i, (k, v) in enumerate(facts):
    y = 3.45 + i * 0.75
    txt(s, k, M + 0.35, y, 1.2, 0.3, size=10, bold=True, font=MONO, color=MID, spacing=1.5)
    txt(s, v, M + 0.35, y + 0.27, 3.6, 0.4, size=16, color=WHITE)
txt(s, "What happens to Ama today", 5.45, 1.75, 7.2, 0.45, size=18, bold=True)
pains = [("FaUsers", "The queue", "87 beds, one office, and everyone arrives at 8 am."),
         ("FaUserSecret", "The agent", "Someone on WhatsApp sells her a bed that was never his."),
         ("FaClone", "The double", "Two students, one bed, one very awkward first night."),
         ("FaFileInvoiceDollar", "The receipt", "Her proof of payment is a photo of a bank slip, checked by hand.")]
for i, (ic, head, body) in enumerate(pains):
    y = 2.35 + i * 1.02
    badge(s, ic, 5.45, y + 0.02, 0.66, head)
    txt(s, head, 6.35, y, 6.3, 0.36, size=17, bold=True)
    txt(s, body, 6.35, y + 0.38, 6.3, 0.5, size=15, color=GREY)
txt(s, "The real problem is trust: is the bed she paid for really hers?", 5.45, 6.4, 7.3, 0.4, size=15, italic=True, bold=True, color=RED)

# ================= 3. What Ama does instead =================
s = content_slide("Criteria 1 and 2 · Innovation", "What Ama does instead")
picture(s, "chooser_c.png", M, 1.7, h=4.1, name="Bed chooser screenshot", border="D9D9DE")
picture(s, "pay_c.png", 6.15, 1.7, h=4.1, name="Payment screenshot", border="D9D9DE")
steps = [(M, "1", "Picks her exact bed", "Free beds outlined in red. Other gender rooms greyed out."),
         (6.15, "2", "Holds it 15 days and pays", "Fee plus 3% shown up front. Demo: no real money.")]
for x, n, head, body in steps:
    label_shape(s, MSO_SHAPE.OVAL, n, x, 5.95, 0.5, 0.5, RED, WHITE, size=16, name="Step " + n)
    txt(s, head, x + 0.65, 5.92, 4.6, 0.35, size=16, bold=True)
    txt(s, body, x + 0.65, 6.28, 4.6, 0.6, size=13, color=GREY)
card(s, 10.95, 1.7, 1.78, 5.2, "Promise card", fill=RED)
label_shape(s, MSO_SHAPE.OVAL, "3", 11.59, 1.95, 0.5, 0.5, WHITE, RED, size=16, name="Step 3")
txt(s, "Gets a token and QR code for check in", 11.1, 2.6, 1.48, 1.3, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txt(s, "No queue.\n\nNo agent.\n\nNo double booking.", 11.1, 4.1, 1.48, 2.6, size=17, bold=True, font=HEAD, color=WHITE, align=PP_ALIGN.CENTER)

# ================= 4. Process model =================
s = content_slide("Process model", "The client changed the brief three times. Good.")
steps = [("1", "First prototype", "6 client requirements"), ("2", "Feedback round", "+9 requirements"),
         ("3", "Feedback round", "+14 requirements"), ("4", "Redesign", "Lancaster colours, mobile first"),
         ("5", "Backend", "Supabase database and Paystack"), ("6", "Refactor", "Design patterns, demo gateway")]
sw, gap, ty = 1.92, 0.12, 1.85
arrow(s, M + 0.35, ty + 0.35, M + 0.35 + 5 * (sw + gap), ty + 0.35, color=MID, width=2, end=None, name="Timeline line")
for i, (n, head, body) in enumerate(steps):
    x = M + i * (sw + gap)
    label_shape(s, MSO_SHAPE.OVAL, n, x, ty, 0.7, 0.7, RED if i == 5 else INK, WHITE, size=18, line=WHITE, line_w=2, name=f"Increment {n}")
    txt(s, head, x, ty + 0.85, sw, 0.35, size=15, bold=True)
    txt(s, body, x, ty + 1.2, sw, 0.6, size=13, color=GREY)
card(s, M, 4.0, 5.9, 2.7, "Why not waterfall card")
txt(s, "Why not waterfall?", M + 0.3, 4.2, 5.3, 0.4, size=18, bold=True)
txt(s, x=M + 0.3, y=4.65, w=5.3, h=1.9, **bullets([
    "6 requirements became 29. A fixed specification would have been out of date before the first line of code.",
    "Each round, the client used a working prototype and told us what was missing: incremental delivery with prototyping (Sommerville).",
], color=GREY, space=6))
card(s, 6.83, 4.0, 5.9, 2.7, "User story card", fill=TINT)
txt(s, "USER STORY · ROUND 3", 7.13, 4.2, 5.3, 0.3, size=11, bold=True, font=MONO, color=DEEP, spacing=1.5)
txt(s, "“As a fresher, I want to reserve a specific bed for 15 days, so that I do not lose it while my family sends the money.”",
    7.13, 4.55, 5.3, 1.05, size=16, italic=True, font=HEAD)
txt(s, "Accepted when: the bed shows as taken to everyone else, and is released by itself after 15 days if unpaid.",
    7.13, 5.75, 5.3, 0.8, size=13, color=GREY)

# ================= 5. Requirements =================
s = content_slide("Requirements engineering", "29 requirements, sorted three ways")
cols = [("FaTasks", "Functional", "What it does", ["Apply with a first and second room choice", "Choose and reserve one bed for 15 days",
                                                  "Pay, then get an invoice and booking token", "Waiting list alert when a bed frees up",
                                                  "Manager checks students in by token", "Admin exports payments to Excel and PDF"]),
        ("FaTachometerAlt", "Non functional", "How well", ["No double booking, even when two students click at once", "Works on a 390 pixel phone screen",
                                                          "Bed changes reach every screen within seconds",
                                                          "Prices worked out on the server, never trusted from the browser",
                                                          "Secret keys never reach the browser"]),
        ("FaUniversity", "Domain", "The university's rules", ["Rooms are single gender", "Maria: rooms 1 to 19, 48 beds. Camille: rooms 20 to 42, 39 beds",
                                                             "Applicants must be 18 or older", "Freshers, and students who lived in a hostel last year",
                                                             "9 month tenancy, paid in full before check in"])]
for i, (ic, head, sub, items) in enumerate(cols):
    x, cw = M + i * 4.1, 3.85
    card(s, x, 1.7, cw, 5.05, head + " card", fill=TINT if i == 1 else CONCRETE)
    badge(s, ic, x + 0.3, 1.95, 0.6, head)
    txt(s, head, x + 1.05, 1.9, cw - 1.3, 0.38, size=19, bold=True)
    txt(s, sub.upper(), x + 1.05, 2.28, cw - 1.3, 0.3, size=10, bold=True, font=MONO, color=RED, spacing=1)
    txt(s, x=x + 0.3, y=2.8, w=cw - 0.55, h=3.8, **bullets(items))

# ================= 6. Use case diagram =================
s = content_slide("UML · Use case diagram", "Five actors, eleven things to do")
bx, by, bw, bh = 2.55, 1.6, 8.2, 5.2
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, bx, by, bw, bh, fill=CONCRETE, line=MID, radius=0.08, name="System boundary")
label(s, "ROOMRIGHT SYSTEM", bx + 0.2, by + 0.08, 3, size=10, align=PP_ALIGN.LEFT, bold=True, font=MONO)


def use_case(text, x, y):
    label_shape(s, MSO_SHAPE.OVAL, text, x, y, 2.45, 0.6, WHITE, INK, size=12, bold=False, line=RED, line_w=1.25, name="Use case " + text)
    return dict(x=x, y=y, cy=y + 0.3, r=x + 2.45)


L1, L2 = 3.2, 7.45
U = dict(signup=use_case("Sign up with verified ID", L1, 1.95), apply=use_case("Apply for a hostel", L1, 2.73),
         reserve=use_case("Choose and reserve a bed", L1, 3.51), pay=use_case("Pay for the bed", L1, 4.29),
         wait=use_case("Join the waiting list", L1, 5.07), report=use_case("Report a room problem", L1, 5.85),
         checkin=use_case("Check a student in", L2, 1.95), rooms=use_case("Manage rooms and contents", L2, 2.73),
         export=use_case("Export payments", L2, 3.51), codes=use_case("Manage staff access", L2, 4.29),
         imports=use_case("Import admission records", L2, 5.07))


def actor(icon, name, x, y, sub=None):
    badge(s, icon, x + 0.4, y, 0.75, name, bg=INK)
    label(s, name, x - 0.1, y + 0.8, 1.75, size=13, color=INK, bold=True)
    if sub:
        label(s, sub, x - 0.1, y + 1.08, 1.75)
    return dict(x=x + 0.775, y=y + 0.375)


def assoc(a, u, right=False):
    arrow(s, a["x"] + (-0.4 if right else 0.4), a["y"], u["r"] if right else u["x"], u["cy"], color=MID, width=1, end=None, name="Association")


a_stu = actor("FaUserGraduate", "Student", 0.55, 2.6, "new or returning")
a_pay = actor("FaCreditCard", "Paystack", 0.55, 4.95, "payment service")
a_mgr = actor("FaUserTie", "Hostel manager", 11.05, 1.65)
a_adm = actor("FaUserShield", "Administrator", 11.05, 3.45)
a_rec = actor("FaDatabase", "Admission records", 11.05, 5.25, "university data")
for k in ("signup", "apply", "reserve", "pay", "wait", "report"):
    assoc(a_stu, U[k])
assoc(a_pay, U["pay"])
for k in ("checkin", "rooms"):
    assoc(a_mgr, U[k], right=True)
for k in ("export", "codes", "imports"):
    assoc(a_adm, U[k], right=True)
assoc(a_rec, U["imports"], right=True)
label(s, "Sign up is checked against the imported admission records.", L2 - 0.3, 6.1, 3.3, size=11, italic=True)

# ================= 7. Architecture =================
s = content_slide("Architecture · Clean Architecture", "Swap the plug, keep the rules")
layers = [("Presentation", "Student, manager and admin screens (the View in MVC)", CONCRETE, INK),
          ("Domain", "FeeCalculator · ApplicationLifecycle · Checkout · booking events (the Model)", TINT, DEEP),
          ("Ports", "BookingRepository · PaymentGateway: interfaces the domain owns", CONCRETE, INK),
          ("Adapters", "BrowserRepository · LiveRepository · DemoGateway · Paystack checkout", CONCRETE, INK)]
for i, (name, desc, fill, fg) in enumerate(layers):
    y = 1.7 + i * 0.95
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M, y, 7.3, 0.78, fill=fill, radius=0.1, name=name + " layer")
    txt(s, name, M + 0.25, y, 1.7, 0.78, size=16, bold=True, color=fg, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, desc, M + 2.0, y, 5.15, 0.78, size=13, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, M + 3.65, 5.5, M + 3.65, 5.86, color=MID, begin="triangle", name="Network link")
label(s, "Internet (HTTPS)", M + 3.8, 5.53, 3.0, italic=True, align=PP_ALIGN.LEFT)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M, 5.9, 7.3, 0.9, fill=INK, radius=0.1, name="Server layer")
txt(s, "Server", M + 0.25, 5.9, 1.7, 0.9, size=16, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "Supabase: Postgres with row level security, about 40 checked database functions, Realtime, and edge functions for Paystack",
    M + 2.0, 5.9, 5.15, 0.9, size=13, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
card(s, 8.3, 1.7, 4.43, 5.1, "Dependency rule card")
badge(s, "FaArrowDown", 8.6, 1.95, 0.6, "Dependency")
txt(s, "The dependency rule", 9.35, 1.95, 3.2, 0.6, size=18, bold=True, anchor=MSO_ANCHOR.MIDDLE)
txt(s, x=8.6, y=2.75, w=3.9, h=3.9, **bullets([
    "The domain never names localStorage, Supabase or Paystack. It only knows the two ports.",
    "Demo and live differ by one line at start up: which adapter is plugged in.",
    "The database is the source of truth. The browser asks; the server decides who gets a bed.",
    "MVC: screens are the View, the event handler is the Controller, domain plus database is the Model.",
], color=GREY, space=8))

# ================= 8. Sequence diagram =================
s = content_slide("UML · Sequence diagram", "Nine messages between a click and a key")
lifelines = [("Ama", 1.55), ("Website", 4.6), ("Database", 7.65), ("Payment gateway", 10.7)]
X = dict(lifelines)
for name, x in lifelines:
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, name, x - 0.95, 1.65, 1.9, 0.48, RED if name == "Ama" else INK, WHITE, size=13, radius=0.08, name="Lifeline " + name)
    arrow(s, x, 2.13, x, 6.55, color=MID, width=1, dash=MSO_LINE.DASH, end=None, name="Lifeline line " + name)
msgs = [("Ama", "Website", "1  Choose Room 1, Bed A", False),
        ("Website", "Database", "2  reserve_bed(\"1-0\")", False),
        ("Database", "Database", "3  Lock room, check gender and bed", False),
        ("Database", "Website", "4  Held for 15 days", True),
        ("Website", "Database", "5  start_payment: fee + 3%, set by server", False),
        ("Website", "Payment gateway", "6  pay(order)", False),
        ("Payment gateway", "Database", "7  Verify: amount must match", True),
        ("Database", "Website", "8  Paid: invoice and booking token", True),
        ("Website", "Ama", "9  “Your bed is ready” with QR code", True)]
for i, (a, b, text, reply) in enumerate(msgs):
    y, x1, x2 = 2.45 + i * 0.47, X[a], X[b]
    if a == b:
        shape(s, MSO_SHAPE.RECTANGLE, x1, y - 0.12, 0.35, 0.3, line=RED, line_w=1.25, name="Self call")
        txt(s, text, x1 + 0.45, y - 0.16, 2.55, 0.36, size=12, color=RED, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        continue
    arrow(s, x1, y + 0.1, x2, y + 0.1, color=MID if reply else INK, dash=MSO_LINE.DASH if reply else None, name="Message " + text[:2].strip())
    lx, lw = min(x1, x2), abs(x2 - x1)
    if lw > 4:
        lx, lw = (x1, 3.05) if x2 > x1 else (x2 - 3.05, 3.05)
    txt(s, text, lx + 0.1, y - 0.22, lw - 0.2, 0.3, size=12, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
txt(s, "Dashed arrows are replies. Step 7 is why nobody can pay less than the real price.", M, 6.65, 11.3, 0.28, size=12, italic=True, color=GREY)

# ================= 9. State diagram =================
s = content_slide("UML · State diagram", "An application cannot skip the queue")


def state(text, x, y, fill=WHITE, fg=INK):
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, text, x, y, 1.5, 0.75, fill, fg, size=16,
                line=fill if fg == WHITE else INK, line_w=1.5, radius=0.2, name="State " + text)
    return dict(x=x, y=y, r=x + 1.5, cy=y + 0.375, cx=x + 0.75, b=y + 0.75)


shape(s, MSO_SHAPE.OVAL, M, 2.7, 0.32, 0.32, fill=INK, name="Start")
sA, sR = state("Applied", 1.3, 2.48), state("Reserved", 4.25, 2.48, TINT)
sP, sC = state("Paid", 7.15, 2.48, RED, WHITE), state("Checked in", 7.15, 4.65, INK, WHITE)
sW = state("Withdrawn", 1.3, 4.65)
arrow(s, M + 0.32, 2.86, sA["x"], 2.86, color=INK)
label(s, "submit", M - 0.1, 2.27, 0.9)
arrow(s, sA["r"], 2.7, sR["x"], 2.7, color=INK)
txt(s, "reserve a bed", sA["r"], 1.9, sR["x"] - sA["r"], 0.72, size=12, color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
arrow(s, sR["x"], 3.05, sA["r"], 3.05, color=RED, width=2)
txt(s, "released, or 15 days pass", sA["r"], 3.15, sR["x"] - sA["r"], 0.6, size=12, color=RED, bold=True, align=PP_ALIGN.CENTER)
arrow(s, sR["r"], sR["cy"], sP["x"], sP["cy"], color=INK)
txt(s, "payment verified", sR["r"], 1.9, sP["x"] - sR["r"], 0.9, size=12, color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
arrow(s, sP["cx"], sP["b"], sC["cx"], sC["y"], color=INK)
label(s, "token checked", sP["cx"] - 1.6, 3.75, 1.5, size=12, align=PP_ALIGN.RIGHT)
arrow(s, sA["cx"], sA["b"], sW["cx"], sW["y"], color=INK)
label(s, "withdraw", sA["cx"] + 0.1, 3.75, 1.5, size=12, align=PP_ALIGN.LEFT)
card(s, 8.95, 1.7, 3.78, 5.1, "Code card", fill=INK)
txt(s, "STATE PATTERN IN THE CODE", 9.2, 1.92, 3.4, 0.3, size=11, bold=True, font=MONO, color=AMBER, spacing=1)
txt(s, "class ReservedState\n  pay     → paid\n  release → applied\n\nlifecycle.move(app, \"pay\")", 9.2, 2.35, 3.4, 1.8,
    size=13, font=MONO, color=TINT)
txt(s, "Each state lists the moves it allows. Applied straight to Paid throws an error instead of corrupting a booking.",
    9.2, 4.3, 3.35, 1.4, size=14, color=WHITE)
txt(s, "The database enforces the same rules, so a broken browser cannot skip a state.", 9.2, 5.8, 3.35, 0.85, size=13, italic=True, color=MID)
txt(s, "The red arrow is the 15 day rule: an unpaid bed goes back on offer by itself, and the next student on the waiting list is told.",
    M, 5.85, 8.0, 0.8, size=14, color=GREY)

# ================= 10. Class diagram =================
s = content_slide("UML · Class diagram · Design patterns", "Four patterns doing the heavy lifting")


def klass(name, ops, x, y, w, iface=False, dashed=False):
    hh = 0.36
    oh = 0.26 * len(ops) + 0.1 if ops else 0
    edge, dash = (MID, MSO_LINE.DASH) if dashed else (INK, None)
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, hh + oh, fill=WHITE, line=edge, line_w=1.1, dash=dash, name="Class " + name)
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, hh, fill=TINT if iface else CONCRETE, line=edge, line_w=1.1, dash=dash, name="Class header " + name)
    txt(s, ("«interface» " if iface else "") + name, x, y, w, hh, size=12, bold=True, italic=iface, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE, color=MID if dashed else INK)
    if ops:
        txt(s, "\n".join(ops), x + 0.1, y + hh + 0.04, w - 0.15, oh - 0.06, size=11, font=MONO, color=GREY)
    return dict(x=x, y=y, w=w, cx=x + w / 2, b=y + hh + oh, r=x + w)


def zone(title, x, y, w, h):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=CONCRETE, radius=0.1, name=title + " zone")
    txt(s, title.upper(), x + 0.15, y + 0.1, w - 0.3, 0.3, size=11, bold=True, font=MONO, color=RED, spacing=1)


zh, zw = 2.5, 5.95
z1x, z2x, z1y, z2y = M, M + zw + 0.2, 1.65, 4.3
zone("Strategy · how to pay", z1x, z1y, zw, zh)
k_check = klass("Checkout", ["quote(fee)", "pay(order)"], z1x + 0.2, z1y + 0.5, 1.9)
k_gate = klass("PaymentGateway", ["pay(order)"], z1x + 2.8, z1y + 0.5, 2.9, iface=True)
k_demo = klass("DemoGateway", [], z1x + 2.8, z1y + 1.7, 1.4)
k_ps = klass("Paystack (next)", [], z1x + 4.3, z1y + 1.7, 1.4, dashed=True)
k_fee = klass("FeeCalculator", ["quote(): +3%"], z1x + 0.2, z1y + 1.6, 1.9)
arrow(s, k_check["r"], k_check["y"] + 0.4, k_gate["x"], k_gate["y"] + 0.4, color=INK)
arrow(s, k_demo["cx"], k_demo["y"], k_demo["cx"], k_gate["b"], color=INK)
arrow(s, k_ps["cx"], k_ps["y"], k_ps["cx"], k_gate["b"], color=MID, dash=MSO_LINE.DASH)
arrow(s, k_check["cx"], k_check["b"], k_fee["cx"], k_fee["y"], color=INK)
zone("State · application status", z2x, z1y, zw, zh)
k_life = klass("ApplicationLifecycle", ["can(app, event)", "move(app, event)"], z2x + 0.2, z1y + 0.5, 2.6)
k_state = klass("ApplicationState", ["next(event)"], z2x + 3.25, z1y + 0.5, 2.5)
arrow(s, k_life["r"], k_life["y"] + 0.4, k_state["x"], k_state["y"] + 0.4, color=INK)
bus_y = (max(k_life["b"], k_state["b"]) + z1y + 1.8) / 2
subs = [klass(n, [], z2x + 0.2 + i * 1.42, z1y + 1.8, 1.3) for i, n in enumerate(["Applied", "Reserved", "Paid", "CheckedIn"])]
for k in subs:
    arrow(s, k["cx"], k["y"], k["cx"], bus_y, color=INK, end=None, name="Generalization branch")
arrow(s, subs[0]["cx"], bus_y, subs[-1]["cx"], bus_y, color=INK, end=None, name="Generalization bus")
arrow(s, k_state["cx"], bus_y, k_state["cx"], k_state["b"], color=INK, name="Generalization to ApplicationState")
zone("Observer · after every booking change", z1x, z2y, zw, zh)
k_sub = klass("Subject", ["subscribe(o)", "notify(data)"], z1x + 0.2, z2y + 0.5, 2.0)
for i, n in enumerate(["WaitlistNotifier", "SaveToRepository", "ScreenRefresher"]):
    k = klass(n, ["update()"], z1x + 2.75, z2y + 0.46 + i * 0.66, 2.95)
    arrow(s, k_sub["r"], k_sub["y"] + 0.45, k["x"], k["y"] + 0.3, color=INK)
zone("Repository · where bookings live", z2x, z2y, zw, zh)
k_repo = klass("BookingRepository", ["load()", "save(data)", "latest()"], z2x + 1.6, z2y + 0.46, 2.8, iface=True)
k_br = klass("BrowserRepository", ["demo: this browser"], z2x + 0.2, z2y + 1.7, 2.6)
k_lr = klass("LiveRepository", ["live: Supabase"], z2x + 3.15, z2y + 1.7, 2.6)
arrow(s, k_br["cx"], k_br["y"], k_repo["x"] + 0.7, k_repo["b"], color=INK)
arrow(s, k_lr["cx"], k_lr["y"], k_repo["r"] - 0.7, k_repo["b"], color=INK)

# ================= 11. SOLID =================
s = content_slide("Design principles", "SOLID, with receipts")
solid = [("S", "Single responsibility", "FeeCalculator only does money. ApplicationLifecycle only does status rules."),
         ("O", "Open for extension, closed for change", "A new way to pay is a new gateway class. Checkout is not edited."),
         ("L", "Liskov substitution", "BrowserRepository and LiveRepository swap at start up. The rest of the code cannot tell which is in use."),
         ("I", "Interface segregation", "PaymentGateway asks for one method, pay(). Nothing a gateway does not need."),
         ("D", "Dependency inversion", "The domain depends on BookingRepository and PaymentGateway, not on localStorage or Paystack.")]
for i, (letter, head, body) in enumerate(solid):
    y = 1.7 + i * 0.98
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, letter, M, y, 0.8, 0.8, RED, WHITE, size=28, font=HEAD, radius=0.12, name="Letter " + letter)
    txt(s, head, M + 1.05, y, 3.6, 0.8, size=17, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M + 4.75, y, 7.38, 0.8, fill=CONCRETE, radius=0.1, name="Receipt " + letter)
    txt(s, body, M + 4.95, y, 7.0, 0.8, size=15, color=GREY, anchor=MSO_ANCHOR.MIDDLE)

# ================= 12. Quiz =================
s = new_slide(RED)
txt(s, "QUICK QUESTION FOR THE ROOM", M, 0.55, 9, 0.3, size=12, bold=True, font=MONO, color=WHITE, spacing=2)
txt(s, "Ama and Efua tap Room 1, Bed A in the same second.", M, 1.1, 12.1, 0.9, size=36, bold=True, font=HEAD, color=WHITE)
txt(s, "Who gets it?", M, 2.0, 12.1, 0.9, size=36, bold=True, font=HEAD, color=AMBER)
opts = [("A", "Ama"), ("B", "Efua"), ("C", "Both of them"), ("D", "Nobody. The server crashes.")]
for i, (k, v) in enumerate(opts):
    x, y = M + (i % 2) * 6.15, 3.45 + (i // 2) * 1.55
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 5.95, 1.3, fill=WHITE, radius=0.16, name="Option " + k)
    label_shape(s, MSO_SHAPE.OVAL, k, x + 0.3, y + 0.25, 0.8, 0.8, RED, WHITE, size=24, font=HEAD, name="Letter " + k)
    txt(s, v, x + 1.35, y, 4.4, 1.3, size=22, bold=True, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "Hands up.", M, 6.7, 6, 0.4, size=16, italic=True, bold=True, color=TINT)

# ================= 13. Answer =================
s = content_slide("The answer · correctness", "Whoever the database locks first. Never both.")
transition(s, "push", dir="u")   # a stronger move for the reveal
card(s, M, 1.7, 5.0, 5.05, "Race card")
badge(s, "FaUserGraduate", M + 0.45, 2.0, 0.75, "Ama", bg=RED)
badge(s, "FaUserGraduate", M + 3.8, 2.0, 0.75, "Efua", bg=INK)
label(s, "Ama", M + 0.2, 2.8, 1.25, size=13, color=INK, bold=True)
label(s, "Efua", M + 3.55, 2.8, 1.25, size=13, color=INK, bold=True)
label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, "Room 1 · Bed A", M + 1.3, 3.6, 2.4, 0.66, INK, WHITE, size=14, radius=0.1, name="Contested bed", font=MONO)
arrow(s, M + 0.85, 3.15, M + 1.6, 3.6, color=INK)
arrow(s, M + 4.15, 3.15, M + 3.4, 3.6, color=INK)
label(s, "same second", M + 1.3, 3.18, 2.4, italic=True)
badge(s, "FaCheck", M + 0.45, 4.6, 0.6, "Winner", bg=GREEN)
txt(s, "Ama's request locks the room first. She gets the bed.", M + 1.2, 4.55, 3.6, 0.7, size=14, bold=True, anchor=MSO_ANCHOR.MIDDLE)
badge(s, "FaTimes", M + 0.45, 5.45, 0.6, "Refused", bg=GREY)
txt(s, "Efua sees: “Someone else just took this bed. Choose another bed.”", M + 1.2, 5.4, 3.6, 0.75, size=14, color=GREY, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "Tested with simultaneous requests: one wins every time.", M + 0.3, 6.3, 4.5, 0.35, size=12, italic=True, color=GREY)
defences = [("FaLock", "Lock the room", "Every request that gives out a bed locks that room first, so requests for one room happen one at a time. The same lock enforces single gender rooms."),
            ("FaFingerprint", "A unique index", "The database refuses to store two live bookings for one bed, even if a future code change has a bug."),
            ("FaShieldAlt", "No direct writes", "Students cannot edit tables. They can only call checked database functions, and row level security hides other students' data.")]
txt(s, "THREE LAYERS OF DEFENCE", 6.05, 1.75, 6.5, 0.3, size=11, bold=True, font=MONO, color=RED, spacing=1.5)
for i, (ic, head, body) in enumerate(defences):
    y = 2.2 + i * 1.5
    badge(s, ic, 6.05, y + 0.05, 0.7, head)
    txt(s, head, 7.0, y, 5.7, 0.4, size=18, bold=True)
    txt(s, body, 7.0, y + 0.43, 5.7, 1.0, size=14, color=GREY)

# ================= 14. SDGs =================
s = content_slide("Criterion 3 · SDG relevance", "Who wins, and which SDGs it serves")
sdgs = [("C5192D", "4", "Quality Education", "FaGraduationCap", "Students secure a bed near their lectures before term starts, so housing stress does not eat into study time."),
        ("00689D", "16", "Peace, Justice and Strong Institutions", "FaBalanceScale", "Target 16.5, reduce corruption: no cash to agents, every booking and payment is traceable in an audit log."),
        ("FD6925", "9", "Industry, Innovation and Infrastructure", "FaNetworkWired", "Digital infrastructure the university owns: live data, online payment, records the admin can export.")]
for i, (col, num, head, ic, body) in enumerate(sdgs):
    x, cw, y = M + i * 4.1, 3.85, 1.7
    card(s, x, y, cw, 3.45, "SDG card " + num)
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, "SDG " + num, x + 0.3, y + 0.3, 1.35, 0.6, col, WHITE, size=18, radius=0.1, name="SDG badge " + num)
    p = s.shapes.add_picture(str(ASSETS / "icons" / (ic + ".png")), Inches(x + cw - 0.95), Inches(y + 0.3), Inches(0.6), Inches(0.6))
    p.name = "SDG icon " + num
    txt(s, head, x + 0.3, y + 1.08, cw - 0.6, 0.7, size=17, bold=True)
    txt(s, body, x + 0.3, y + 1.82, cw - 0.6, 1.5, size=14, color=GREY)
for i, (who, gain) in enumerate([("Students", "See free beds, book from a phone, get proof of payment"),
                                 ("Hostel managers", "Check students in by token, no paper receipts"),
                                 ("Administration", "Payment reports in Excel and PDF in one click")]):
    x = M + i * 4.1
    txt(s, who.upper(), x, 5.45, 3.85, 0.3, size=11, bold=True, font=MONO, color=RED, spacing=1.5)
    txt(s, gain, x, 5.8, 3.85, 0.8, size=15)

# ================= 15. Technical debt =================
s = content_slide("Self admitted technical debt (SATD)", "What is not finished, in our own words")
txt(s, "THE DEBT", M + 0.8, 1.7, 5.4, 0.3, size=11, bold=True, font=MONO, color=RED, spacing=1.5)
txt(s, "THE NEXT STEP", 7.0, 1.7, 5.6, 0.3, size=11, bold=True, font=MONO, color=GREEN, spacing=1.5)
debt = [("The site is one large HTML file, about 300 KB", "Split it into modules with a build step"),
        ("Live Paystack checkout is not behind PaymentGateway", "Move it into a PaystackGateway class"),
        ("Staff pages and reports run only in the demo", "Connect manager and admin pages to Supabase"),
        ("No real room photos or map pins yet", "Collect them from hostel management"),
        ("Admission records sync needs SharePoint access", "Request approval from university IT")]
for i, (a, b) in enumerate(debt):
    y = 2.15 + i * 0.92
    label_shape(s, MSO_SHAPE.OVAL, str(i + 1), M, y + 0.1, 0.56, 0.56, AMBER, INK, size=15, name=f"Debt {i + 1}")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M + 0.8, y, 5.45, 0.76, fill=CONCRETE, radius=0.1, name=f"Debt card {i + 1}")
    txt(s, a, M + 1.0, y, 5.1, 0.76, size=15, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, M + 6.3, y + 0.38, 6.95, y + 0.38, color=MID, name=f"Debt arrow {i + 1}")
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 7.0, y, 5.73, 0.76, fill=WHITE, line="D9D9DE", radius=0.1, name=f"Fix card {i + 1}")
    txt(s, b, 7.2, y, 5.4, 0.76, size=15, bold=True, anchor=MSO_ANCHOR.MIDDLE)

# ================= 16. Questions =================
s = new_slide(INK)
txt(s, "EVERY BED BOOKED", M, 0.55, 9, 0.3, size=12, bold=True, font=MONO, color=AMBER, spacing=2)
txt(s, "None of them twice.", M, 0.9, 8, 1.0, size=44, bold=True, font=HEAD, color=WHITE)
txt(s, "Questions?", 8.0, 0.9, 4.73, 1.0, size=44, bold=True, font=HEAD, color=AMBER, align=PP_ALIGN.RIGHT)
txt(s, "Try it: rendrstudiogh.github.io/RENDR/roomright   ·   add ?demo=1 for the demo, no real money", M, 2.05, 12.1, 0.4, size=15, color=WHITE)
txt(s, NAMES, M, 2.5, 8, 0.35, size=13, color=MID, name="Group names")
picture(s, "facade_booked.png", 0, H - ART_H, w=W, name="Window Census: every bed booked")

prs.core_properties.title = "RoomRight: hostel booking for Lancaster University Ghana"
prs.core_properties.subject = "GHSCC.211 Software Design group project"
prs.core_properties.author = "RoomRight project team"
assert count == len(SCRIPT), (count, len(SCRIPT))
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
