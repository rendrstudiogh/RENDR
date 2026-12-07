"""Builds the RoomRight GHSCC.211 presentation with python-pptx.

Run:  python3 presentation/build_deck.py
Out:  presentation/RoomRight_GHSCC211.pptx

Every diagram is drawn with native PowerPoint shapes, so it can be edited in PowerPoint.
Speaker notes are on every slide. Replace [Group member names] on slides 1 and 14.
"""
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
ASSETS = HERE / "assets"
OUT = HERE / "RoomRight_GHSCC211.pptx"

# Lancaster red, with greys and white
RED, DEEP, INK, GREY, MID = "B5121B", "7A0C12", "18181B", "52525B", "8A8A94"
TINT, SOFT, WHITE, GOLD, GREEN = "FBE9EA", "F3F3F5", "FFFFFF", "E3A72F", "2E7D4F"
HEAD, BODY, MONO = "Cambria", "Calibri", "Courier New"
W, H, M = 13.333, 7.5, 0.6
FOOTER = "RoomRight · GHSCC.211 Software Design"
NAMES = "[Group member names]"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
slide_no = 0


def rgb(h):
    return RGBColor.from_string(h)


def no_shadow(shape):
    shape.shadow.inherit = False


# ---------- text ----------
def _style_run(run, size, color, bold, italic, font):
    f = run.font
    f.size, f.bold, f.italic, f.name = Pt(size), bold, italic, font
    f.color.rgb = rgb(color)


def _bullet(paragraph, size):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("marL", str(Emu(Inches(0.25))))
    pPr.set("indent", str(-Emu(Inches(0.22))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    bu = etree.SubElement(pPr, qn("a:buChar"))
    bu.set("char", "•")


def fill_frame(tf, text, size=14, color=INK, bold=False, italic=False, font=BODY, align=PP_ALIGN.LEFT,
               anchor=MSO_ANCHOR.TOP, bullets=False, space_after=0, margin=0.0, link=None):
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
        run = p.add_run()
        run.text = line
        _style_run(run, size, color, bold, italic, font)
        if link:
            run.hyperlink.address = link
        if bullets:
            _bullet(p, size)


def txt(s, text, x, y, w, h, name=None, **o):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    fill_frame(box.text_frame, text, **o)
    return box


# ---------- shapes ----------
def shape(s, kind, x, y, w, h, fill=None, line=None, line_w=1.0, radius=None, name=None, dash=None):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    no_shadow(sh)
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


def card(s, x, y, w, h, name, fill=SOFT):
    return shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=fill, radius=0.12, name=name)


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


def label(s, text, x, y, w, size=11, color=GREY, align=PP_ALIGN.CENTER, italic=False, bold=False, h=0.3):
    return txt(s, text, x, y, w, h, size=size, color=color, align=align, italic=italic, bold=bold, anchor=MSO_ANCHOR.MIDDLE)


# ---------- slide frames ----------
def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def background(s, color):
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = rgb(color)


def content_slide(title, tag=None, dark=False):
    global slide_no
    slide_no += 1
    s = prs.slides.add_slide(BLANK)
    background(s, INK if dark else WHITE)
    txt(s, title, M, 0.4, 12.1 if (dark or not tag) else 9.0, 0.9, name="Title", size=32, bold=True, font=HEAD,
        color=WHITE if dark else INK, anchor=MSO_ANCHOR.MIDDLE)
    if tag:
        label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, tag, 9.9, 0.66, 2.83, 0.38, TINT, RED, size=11, radius=0.19, name="Criterion tag")
    if not dark:
        txt(s, FOOTER, M, 7.0, 6, 0.3, size=10, color=MID, name="Footer")
    txt(s, str(slide_no), 12.2, 7.0, 0.55, 0.3, size=10, color=MID, align=PP_ALIGN.RIGHT, name="Slide number")
    return s


def bullets(items, size=14, color=INK, space=7):
    return dict(text=items, bullets=True, size=size, color=color, space_after=space)


# ================= 1. Title =================
slide_no += 1
s = prs.slides.add_slide(BLANK)
background(s, RED)
txt(s, "RoomRight", M, 2.0, 6.4, 1.5, name="Title", size=54, bold=True, font=HEAD, color=WHITE, anchor=MSO_ANCHOR.BOTTOM)
txt(s, "Safe, live hostel booking for Lancaster University Ghana", M, 3.6, 6.0, 1.1, size=20, color=WHITE)
txt(s, "GHSCC.211 Software Design · Group project", M, 4.9, 6, 0.35, size=16, bold=True, color=WHITE)
txt(s, NAMES, M, 5.3, 6, 0.35, size=16, color=WHITE, name="Group names")
txt(s, "8 December 2026", M, 5.7, 6, 0.35, size=14, color=TINT)
pic = s.shapes.add_picture(str(ASSETS / "hero.png"), Inches(7.3), Inches(1.55), Inches(5.6), Inches(3.5))
pic.name = "Home page screenshot"
pic.line.color.rgb = rgb(WHITE)
pic.line.width = Pt(2)
txt(s, "rendrstudiogh.github.io/RENDR/roomright", 7.3, 5.2, 5.6, 0.3, size=12, color=TINT, align=PP_ALIGN.RIGHT)
notes(s, "Good morning. We are presenting RoomRight, a booking website for the two on-campus hostels at Lancaster "
         "University Ghana, Maria and Camille. In ten minutes we will cover the problem, our solution, and how we designed "
         "it using the methods from this course: process models, requirements, UML, architecture, SOLID and design patterns. "
         "We will finish with what is still unfinished.")

# ================= 2. Problem =================
s = content_slide("87 beds, no live view, and room for fraud", "Criterion 0 · Problem definition")
for i, (num, cap) in enumerate([("87", "beds in total"), ("48", "beds in Maria, rooms 1 to 19"), ("39", "beds in Camille, rooms 20 to 42")]):
    y = 1.65 + i * 1.65
    card(s, M, y, 4.1, 1.4, f"Stat card {i + 1}")
    txt(s, num, M + 0.3, y + 0.18, 1.9, 1.0, size=54, bold=True, color=RED, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, cap, M + 2.1, y + 0.18, 1.85, 1.0, size=15, color=GREY, anchor=MSO_ANCHOR.MIDDLE)
pains = [
    ("FaClone", "Double booking", "Two students can be promised the same bed when beds are tracked by hand."),
    ("FaUserSecret", "Scams", "Fake agents collect deposits for beds that are not theirs to give."),
    ("FaEyeSlash", "No live availability", "Students cannot see which beds are free without asking the office."),
    ("FaFileInvoiceDollar", "Manual payment checks", "Receipts are matched to students by hand, so mistakes and disputes happen."),
]
for i, (ic, head, body) in enumerate(pains):
    y = 1.65 + i * 1.22
    badge(s, ic, 5.35, y + 0.08, 0.72, head)
    txt(s, head, 6.3, y, 6.4, 0.4, size=18, bold=True)
    txt(s, body, 6.3, y + 0.42, 6.4, 0.6, size=15, color=GREY)
notes(s, "Criterion 0, the problem. There are only 87 beds: 48 in Maria and 39 in Camille. Today students cannot see what is "
         "free, beds can be promised twice, and fake agents take deposits. Payments are checked by hand. So the core problem "
         "is trust: a student needs to know that the bed they paid for is really theirs.")

# ================= 3. Solution =================
s = content_slide("Your exact bed, held 15 days, paid safely", "Criteria 1 and 2 · Innovation")
pic = s.shapes.add_picture(str(ASSETS / "chooser_c.png"), Inches(M), Inches(1.6), Inches(6.0), Inches(4.59))
pic.name = "Bed chooser screenshot"
pic.line.color.rgb = rgb("D9D9DE")
label(s, "Choosing a bed: free beds outlined in red, rooms for the other gender greyed out", M, 6.3, 6.0, italic=True)
feats = [
    ("FaMapMarkedAlt", "Live bed map", "Every window on the model is one real bed. Changes show in seconds."),
    ("FaHourglassHalf", "15 day hold", "A reserved bed is yours while you pay, then released automatically."),
    ("FaIdCard", "Verified sign up", "TAGL or student ID checked against admission records. 18 and over only."),
    ("FaQrcode", "Token and QR at check in", "The hostel manager checks a token, not a paper receipt."),
]
for i, (ic, head, body) in enumerate(feats):
    y = 1.6 + i * 1.18
    badge(s, ic, 7.05, y + 0.05, 0.66, head)
    txt(s, head, 7.95, y, 4.8, 0.38, size=17, bold=True)
    txt(s, body, 7.95, y + 0.4, 4.8, 0.62, size=14, color=GREY)
notes(s, "Our solution. Students apply, then choose their exact room and bed on a live map. The bed is held for 15 days "
         "while they pay. Sign up is checked against admission records, so only real students can book. After payment they "
         "get an invoice and a booking token with a QR code, which the hostel manager checks at the door. That is the "
         "innovation: the bed, not a queue position, is what you book, and fraud has nowhere to hide.")

# ================= 4. Process model =================
s = content_slide("Built in increments, steered by the client", "Process model")
steps = [("1", "First prototype", "6 client requirements"), ("2", "Feedback round", "+9 requirements"),
         ("3", "Feedback round", "+14 requirements"), ("4", "Redesign", "Lancaster colours, mobile first"),
         ("5", "Backend", "Supabase database and Paystack"), ("6", "Refactor", "Design patterns, demo gateway")]
sw, gap, ty = 1.92, 0.12, 1.75
arrow(s, M + 0.35, ty + 0.35, M + 0.35 + 5 * (sw + gap), ty + 0.35, color=MID, width=2, end=None, name="Timeline line")
for i, (n, head, body) in enumerate(steps):
    x = M + i * (sw + gap)
    label_shape(s, MSO_SHAPE.OVAL, n, x, ty, 0.7, 0.7, RED if i == 5 else INK, WHITE, size=18, line=WHITE, line_w=2, name=f"Step {n}")
    txt(s, head, x, ty + 0.85, sw, 0.35, size=15, bold=True)
    txt(s, body, x, ty + 1.2, sw, 0.6, size=13, color=GREY)
card(s, M, 3.95, 5.9, 2.7, "Why this model card")
txt(s, "Why not waterfall?", M + 0.3, 4.15, 5.3, 0.4, size=18, bold=True)
txt(s, x=M + 0.3, y=4.6, w=5.3, h=1.9, **bullets([
    "Requirements grew from 6 to 29 in three rounds. A fixed specification would have been out of date before coding started.",
    "Each round, the client used a working prototype and told us what was missing (Sommerville: incremental delivery with prototyping).",
], color=GREY, space=6))
card(s, 6.83, 3.95, 5.9, 2.7, "User story card", fill=TINT)
txt(s, "A user story from round 3", 7.13, 4.15, 5.3, 0.4, size=18, bold=True, color=DEEP)
txt(s, "“As a fresher, I want to reserve a specific bed for 15 days, so that I do not lose it while my family sends the money.”",
    7.13, 4.6, 5.3, 1.0, size=16, italic=True)
txt(s, "Acceptance: the bed shows as taken to everyone else, and is released automatically after 15 days if unpaid.",
    7.13, 5.65, 5.3, 0.8, size=13, color=GREY)
notes(s, "Process model. We did not use waterfall, because the requirements kept changing: 6 at the start, then 9 more, then "
         "14 more. We built a working prototype, the client used it, and each round of feedback became the next increment. "
         "That is incremental delivery with prototyping from Sommerville, with agile style user stories. Here is one from "
         "round 3, with its acceptance test.")

# ================= 5. Requirements =================
s = content_slide("What it does, how well, and the rules", "Requirements engineering")
cols = [
    ("FaTasks", "Functional", ["Apply with a first and second room choice", "Choose and reserve one bed for 15 days",
                               "Pay, then get an invoice and booking token", "Waiting list alert when a bed frees up",
                               "Manager checks students in by token", "Admin exports payments to Excel and PDF"]),
    ("FaTachometerAlt", "Non functional", ["No double booking, even when two students click at once", "Works on a 390 pixel phone screen",
                                           "Bed changes reach every screen within seconds",
                                           "Prices are worked out on the server, never trusted from the browser",
                                           "Secret keys never reach the browser"]),
    ("FaUniversity", "Domain", ["Rooms are single gender", "Maria: rooms 1 to 19, 48 beds. Camille: rooms 20 to 42, 39 beds",
                                "Applicants must be 18 or older", "Freshers, and students who lived in a hostel last year",
                                "9 month tenancy, paid in full before check in"]),
]
for i, (ic, head, items) in enumerate(cols):
    x, cw = M + i * 4.1, 3.85
    card(s, x, 1.55, cw, 5.15, head + " card", fill=TINT if i == 2 else SOFT)
    badge(s, ic, x + 0.3, 1.8, 0.6, head)
    txt(s, head, x + 1.05, 1.8, cw - 1.3, 0.6, size=20, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, x=x + 0.3, y=2.65, w=cw - 0.55, h=3.9, **bullets(items))
notes(s, "Requirements, split the way the course does. Functional: what the system does, like reserving a bed. Non functional: "
         "how well, like no double booking even when two people click at the same moment, and working on a phone. Domain "
         "requirements come from the university itself: single gender rooms, the exact room numbers, the 18 plus rule and "
         "the 9 month tenancy.")

# ================= 6. Use case diagram =================
s = content_slide("Who uses RoomRight, and for what", "UML · Use case diagram")
bx, by, bw, bh = 2.55, 1.45, 8.2, 5.35
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, bx, by, bw, bh, fill=SOFT, line=MID, radius=0.08, name="System boundary")
label(s, "RoomRight system", bx + 0.2, by + 0.08, 3, size=12, align=PP_ALIGN.LEFT, bold=True)


def use_case(text, x, y):
    label_shape(s, MSO_SHAPE.OVAL, text, x, y, 2.45, 0.62, WHITE, INK, size=12, bold=False, line=RED, line_w=1.25, name="Use case " + text)
    return dict(x=x, y=y, cy=y + 0.31, r=x + 2.45)


L1, L2 = 3.2, 7.45
U = dict(signup=use_case("Sign up with verified ID", L1, 1.85), apply=use_case("Apply for a hostel", L1, 2.65),
         reserve=use_case("Choose and reserve a bed", L1, 3.45), pay=use_case("Pay for the bed", L1, 4.25),
         wait=use_case("Join the waiting list", L1, 5.05), report=use_case("Report a room problem", L1, 5.85),
         checkin=use_case("Check a student in", L2, 1.85), rooms=use_case("Manage rooms and contents", L2, 2.65),
         export=use_case("Export payments", L2, 3.45), codes=use_case("Manage staff access", L2, 4.25),
         imports=use_case("Import admission records", L2, 5.05))


def actor(icon, name, x, y, sub=None):
    badge(s, icon, x + 0.4, y, 0.75, name, bg=INK)
    label(s, name, x - 0.1, y + 0.8, 1.75, size=13, color=INK, bold=True)
    if sub:
        label(s, sub, x - 0.1, y + 1.08, 1.75)
    return dict(x=x + 0.775, y=y + 0.375)


a_stu = actor("FaUserGraduate", "Student", 0.55, 2.55, "new or returning")
a_pay = actor("FaCreditCard", "Paystack", 0.55, 4.95, "payment service")
a_mgr = actor("FaUserTie", "Hostel manager", 11.05, 1.5)
a_adm = actor("FaUserShield", "Administrator", 11.05, 3.4)
a_rec = actor("FaDatabase", "Admission records", 11.05, 5.3, "university data")


def assoc(a, u, right=False):
    arrow(s, a["x"] + (-0.4 if right else 0.4), a["y"], u["r"] if right else u["x"], u["cy"], color=MID, width=1, end=None, name="Association")


for k in ("signup", "apply", "reserve", "pay", "wait", "report"):
    assoc(a_stu, U[k])
assoc(a_pay, U["pay"])
for k in ("checkin", "rooms"):
    assoc(a_mgr, U[k], right=True)
for k in ("export", "codes", "imports"):
    assoc(a_adm, U[k], right=True)
assoc(a_rec, U["imports"], right=True)
label(s, "Sign up is checked against the imported admission records.", L2 - 0.3, 6.1, 3.3, size=11, italic=True)
notes(s, "The use case diagram. Three human actors: the student, new or returning; the hostel manager, who checks students in "
         "and manages rooms; and the administrator, who exports payments and imports admission records. Two external "
         "systems: Paystack takes the money, and the admission records are what sign up is checked against. Everything "
         "inside the box is what we built.")

# ================= 7. Architecture =================
s = content_slide("Layered client and server with adapters", "Architecture")
layers = [("Presentation", "Student, manager and admin screens (the View in MVC)", SOFT, INK),
          ("Domain", "FeeCalculator · ApplicationLifecycle · Checkout · booking events (the Model)", TINT, DEEP),
          ("Ports", "BookingRepository · PaymentGateway: interfaces the domain owns", SOFT, INK),
          ("Adapters", "BrowserRepository · LiveRepository · DemoGateway · Paystack checkout", SOFT, INK)]
for i, (name, desc, fill, fg) in enumerate(layers):
    y = 1.55 + i * 0.98
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M, y, 7.3, 0.8, fill=fill, radius=0.1, name=name + " layer")
    txt(s, name, M + 0.25, y, 1.7, 0.8, size=16, bold=True, color=fg, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, desc, M + 2.0, y, 5.15, 0.8, size=13, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, M + 3.65, 5.42, M + 3.65, 5.82, color=MID, begin="triangle", name="Network link")
label(s, "Internet (HTTPS)", M + 3.8, 5.47, 3.0, italic=True, align=PP_ALIGN.LEFT)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M, 5.85, 7.3, 0.95, fill=INK, radius=0.1, name="Server layer")
txt(s, "Server", M + 0.25, 5.85, 1.7, 0.95, size=16, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "Supabase: Postgres with row level security, about 40 checked database functions, Realtime, and edge functions for Paystack",
    M + 2.0, 5.85, 5.15, 0.95, size=13, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
card(s, 8.3, 1.55, 4.43, 5.25, "Dependency rule card")
badge(s, "FaArrowDown", 8.6, 1.8, 0.6, "Dependency")
txt(s, "The dependency rule", 9.35, 1.8, 3.2, 0.6, size=18, bold=True, anchor=MSO_ANCHOR.MIDDLE)
txt(s, x=8.6, y=2.6, w=3.9, h=4.0, **bullets([
    "The domain never names localStorage, Supabase or Paystack. It only knows the two ports.",
    "Demo mode and live mode differ by one line at start up: which adapter is plugged in.",
    "The database is the source of truth. The browser asks; the server decides who gets a bed.",
    "MVC: screens are the View, the event handler is the Controller, domain plus database is the Model.",
], color=GREY, space=8))
notes(s, "Architecture. It is client and server, and the client is layered. The domain layer holds the rules, and it depends "
         "only on two interfaces it owns: a repository for bookings and a payment gateway. The adapters plug in underneath, "
         "which is clean architecture's ports and adapters. That is why the same code runs as a browser demo or against the "
         "live Supabase database: one line at start up chooses the adapter.")

# ================= 8. Sequence diagram =================
s = content_slide("Reserve and pay: who talks to whom", "UML · Sequence diagram")
lifelines = [("Student", 1.55), ("Website", 4.6), ("Database", 7.65), ("Payment gateway", 10.7)]
X = dict(lifelines)
for name, x in lifelines:
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, name, x - 0.95, 1.45, 1.9, 0.5, INK, WHITE, size=13, radius=0.08, name="Lifeline " + name)
    arrow(s, x, 1.95, x, 6.6, color=MID, width=1, dash=MSO_LINE.DASH, end=None, name="Lifeline line " + name)
msgs = [("Student", "Website", "1  Choose Room 1, Bed A", False),
        ("Website", "Database", "2  reserve_bed(\"1-0\")", False),
        ("Database", "Database", "3  Lock room, check gender and bed", False),
        ("Database", "Website", "4  Reserved until 15 days from now", True),
        ("Website", "Database", "5  start_payment: fee + 3%, set by server", False),
        ("Website", "Payment gateway", "6  pay(order)", False),
        ("Payment gateway", "Database", "7  Verify: amount must match", True),
        ("Database", "Website", "8  Paid: invoice and booking token", True),
        ("Website", "Student", "9  “Your bed is ready” with QR code", True)]
for i, (a, b, text, reply) in enumerate(msgs):
    y, x1, x2 = 2.3 + i * 0.5, X[a], X[b]
    if a == b:
        shape(s, MSO_SHAPE.RECTANGLE, x1, y - 0.12, 0.35, 0.3, line=RED, line_w=1.25, name="Self call")
        txt(s, text, x1 + 0.45, y - 0.16, 2.55, 0.36, size=12, color=RED, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        continue
    arrow(s, x1, y + 0.1, x2, y + 0.1, color=MID if reply else INK, dash=MSO_LINE.DASH if reply else None, name="Message " + text[:2].strip())
    lx, lw = min(x1, x2), abs(x2 - x1)
    if lw > 4:   # long message: keep the label inside its first gap so it does not cross a lifeline
        lx, lw = (x1, 3.05) if x2 > x1 else (x2 - 3.05, 3.05)
    txt(s, text, lx + 0.1, y - 0.22, lw - 0.2, 0.3, size=12, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
txt(s, "Dashed arrows are replies. Step 7 is why a student cannot pay less: the server compares the paid amount with its own price.",
    M, 6.7, 11.3, 0.25, size=11, italic=True, color=GREY)
notes(s, "The sequence diagram for the most important flow. The student picks a bed. The website asks the database to reserve "
         "it. The database locks that room, checks gender and the unique bed rule, then replies with a 15 day hold. When the "
         "student pays, the price comes from the server, fee plus 3 percent, never from the browser. The gateway verifies "
         "the amount, and only then does the database mark it paid and issue the invoice and token.")

# ================= 9. State diagram =================
s = content_slide("Applications move only along these arrows", "UML · State diagram")


def state(text, x, y, fill=WHITE, fg=INK):
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, text, x, y, 1.5, 0.75, fill, fg, size=16,
                line=fill if fg == WHITE else INK, line_w=1.5, radius=0.2, name="State " + text)
    return dict(x=x, y=y, r=x + 1.5, cy=y + 0.375, cx=x + 0.75, b=y + 0.75)


shape(s, MSO_SHAPE.OVAL, M, 2.55, 0.32, 0.32, fill=INK, name="Start")
sA, sR = state("Applied", 1.3, 2.33), state("Reserved", 4.25, 2.33, TINT)
sP, sC = state("Paid", 7.15, 2.33, RED, WHITE), state("Checked in", 7.15, 4.5, INK, WHITE)
sW = state("Withdrawn", 1.3, 4.5)
arrow(s, M + 0.32, 2.71, sA["x"], 2.71, color=INK)
label(s, "submit", M - 0.1, 2.12, 0.9)
arrow(s, sA["r"], 2.55, sR["x"], 2.55, color=INK)
txt(s, "reserve a bed", sA["r"], 1.75, sR["x"] - sA["r"], 0.72, size=12, color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
arrow(s, sR["x"], 2.9, sA["r"], 2.9, color=RED)
txt(s, "released, or 15 days pass", sA["r"], 3.0, sR["x"] - sA["r"], 0.6, size=12, color=RED, bold=True, align=PP_ALIGN.CENTER)
arrow(s, sR["r"], sR["cy"], sP["x"], sP["cy"], color=INK)
txt(s, "payment verified", sR["r"], 1.75, sP["x"] - sR["r"], 0.9, size=12, color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
arrow(s, sP["cx"], sP["b"], sC["cx"], sC["y"], color=INK)
label(s, "token checked", sP["cx"] - 1.6, 3.6, 1.5, size=12, align=PP_ALIGN.RIGHT)
arrow(s, sA["cx"], sA["b"], sW["cx"], sW["y"], color=INK)
label(s, "withdraw", sA["cx"] + 0.1, 3.6, 1.5, size=12, align=PP_ALIGN.LEFT)
card(s, 8.9, 1.55, 3.83, 5.2, "Code card", fill=INK)
txt(s, "State pattern in the code", 9.15, 1.75, 3.4, 0.4, size=16, bold=True, color=WHITE)
txt(s, "class ReservedState\n  pay     → paid\n  release → applied\n\nlifecycle.move(app, \"pay\")", 9.15, 2.25, 3.4, 1.9,
    size=13, font=MONO, color=TINT)
txt(s, "Each state lists the moves it allows. Anything else, like Applied straight to Paid, throws an error instead of corrupting a booking.",
    9.15, 4.25, 3.4, 1.5, size=14, color=WHITE)
txt(s, "The database enforces the same rules, so a broken browser cannot skip a state.", 9.15, 5.75, 3.4, 0.85, size=13, italic=True, color=MID)
txt(s, "The red arrow is the 15 day rule: an unpaid bed goes back on offer by itself, and the next student on the waiting list is told.",
    M, 5.75, 7.9, 0.8, size=14, color=GREY)
notes(s, "The state diagram of an application. It starts as Applied, becomes Reserved when a bed is held, Paid when the "
         "payment is verified, and Checked in at the hostel. The red arrow is the important one: if 15 days pass without "
         "payment, it falls back to Applied and the bed goes back on offer. In the code this is the State pattern: each state "
         "class lists its legal moves, and an illegal move throws.")

# ================= 10. Class diagram =================
s = content_slide("Four design patterns at the core", "UML · Class diagram")


def klass(name, ops, x, y, w, iface=False, dashed=False):
    hh = 0.38
    oh = 0.27 * len(ops) + 0.1 if ops else 0
    edge, dash = (MID, MSO_LINE.DASH) if dashed else (INK, None)
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, hh + oh, fill=WHITE, line=edge, line_w=1.1, dash=dash, name="Class " + name)
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, hh, fill=TINT if iface else SOFT, line=edge, line_w=1.1, dash=dash, name="Class header " + name)
    txt(s, ("«interface» " if iface else "") + name, x, y, w, hh, size=12, bold=True, italic=iface, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE, color=MID if dashed else INK)
    if ops:
        txt(s, "\n".join(ops), x + 0.1, y + hh + 0.04, w - 0.15, oh - 0.06, size=11, font=MONO, color=GREY)
    return dict(x=x, y=y, w=w, cx=x + w / 2, b=y + hh + oh, r=x + w)


def zone(title, x, y, w, h):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=SOFT, radius=0.1, name=title + " zone")
    txt(s, title, x + 0.15, y + 0.08, w - 0.3, 0.3, size=13, bold=True, color=RED)


zh, zw = 2.6, 5.95
z1x, z2x, z1y, z2y = M, M + zw + 0.2, 1.45, 4.2
zone("Strategy: how to pay", z1x, z1y, zw, zh)
k_check = klass("Checkout", ["quote(fee)", "pay(order)"], z1x + 0.2, z1y + 0.5, 1.9)
k_gate = klass("PaymentGateway", ["pay(order)"], z1x + 2.8, z1y + 0.5, 2.9, iface=True)
k_demo = klass("DemoGateway", [], z1x + 2.8, z1y + 1.75, 1.4)
k_ps = klass("Paystack (next)", [], z1x + 4.3, z1y + 1.75, 1.4, dashed=True)
k_fee = klass("FeeCalculator", ["quote(): +3%"], z1x + 0.2, z1y + 1.65, 1.9)
arrow(s, k_check["r"], k_check["y"] + 0.4, k_gate["x"], k_gate["y"] + 0.4, color=INK)
arrow(s, k_demo["cx"], k_demo["y"], k_demo["cx"], k_gate["b"], color=INK)
arrow(s, k_ps["cx"], k_ps["y"], k_ps["cx"], k_gate["b"], color=MID, dash=MSO_LINE.DASH)
arrow(s, k_check["cx"], k_check["b"], k_fee["cx"], k_fee["y"], color=INK)
zone("State: application status", z2x, z1y, zw, zh)
k_life = klass("ApplicationLifecycle", ["can(app, event)", "move(app, event)"], z2x + 0.2, z1y + 0.5, 2.6)
k_state = klass("ApplicationState", ["next(event)"], z2x + 3.25, z1y + 0.5, 2.5)
arrow(s, k_life["r"], k_life["y"] + 0.4, k_state["x"], k_state["y"] + 0.4, color=INK)
for i, n in enumerate(["Applied", "Reserved", "Paid", "CheckedIn"]):
    k = klass(n, [], z2x + 0.2 + i * 1.42, z1y + 1.85, 1.3)
    arrow(s, k["cx"], k["y"], k_state["x"] + 0.4 + i * 0.55, k_state["b"], color=INK)
zone("Observer: after every booking change", z1x, z2y, zw, zh)
k_sub = klass("Subject", ["subscribe(o)", "notify(data)"], z1x + 0.2, z2y + 0.5, 2.0)
for i, n in enumerate(["WaitlistNotifier", "SaveToRepository", "ScreenRefresher"]):
    k = klass(n, ["update()"], z1x + 2.75, z2y + 0.48 + i * 0.68, 2.95)
    arrow(s, k_sub["r"], k_sub["y"] + 0.45, k["x"], k["y"] + 0.3, color=INK)
zone("Repository: where bookings live", z2x, z2y, zw, zh)
k_repo = klass("BookingRepository", ["load()", "save(data)", "latest()"], z2x + 1.6, z2y + 0.48, 2.8, iface=True)
k_br = klass("BrowserRepository", ["demo: this browser"], z2x + 0.2, z2y + 1.75, 2.6)
k_lr = klass("LiveRepository", ["live: Supabase"], z2x + 3.15, z2y + 1.75, 2.6)
arrow(s, k_br["cx"], k_br["y"], k_repo["x"] + 0.7, k_repo["b"], color=INK)
arrow(s, k_lr["cx"], k_lr["y"], k_repo["r"] - 0.7, k_repo["b"], color=INK)
notes(s, "The class diagram, grouped by pattern. Strategy: Checkout pays through any PaymentGateway, so the demo gateway and "
         "Paystack are interchangeable; this mirrors the mobile money and card example from the Strategy lecture. State: the "
         "lifecycle we just saw. Observer: after every booking change, the waiting list, the save and the screen refresh are "
         "told, without the booking code knowing about them. Repository: bookings are stored in the browser in the demo, or "
         "in Supabase when live.")

# ================= 11. SOLID =================
s = content_slide("SOLID in our code, not just on paper", "Design principles")
solid = [("S", "Single responsibility", "FeeCalculator only does money. ApplicationLifecycle only does status rules."),
         ("O", "Open for extension, closed for change", "A new way to pay is a new gateway class. Checkout is not edited."),
         ("L", "Liskov substitution", "BrowserRepository and LiveRepository swap at start up. The rest of the code cannot tell which is in use."),
         ("I", "Interface segregation", "PaymentGateway asks for one method, pay(). Nothing a gateway does not need."),
         ("D", "Dependency inversion", "The domain depends on BookingRepository and PaymentGateway, not on localStorage or Paystack.")]
for i, (letter, head, body) in enumerate(solid):
    y = 1.5 + i * 0.98
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, letter, M, y, 0.8, 0.8, RED, WHITE, size=28, font=HEAD, radius=0.12, name="Letter " + letter)
    txt(s, head, M + 1.05, y, 3.7, 0.8, size=17, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, body, M + 4.85, y, 7.25, 0.8, size=15, color=GREY, anchor=MSO_ANCHOR.MIDDLE)
notes(s, "SOLID, with a real example for each letter. Single responsibility: the fee calculator only calculates fees. Open "
         "closed: adding Paystack as a gateway means a new class, Checkout stays unchanged. Liskov: the browser and live "
         "repositories are swapped at start up and nothing else notices. Interface segregation: the gateway interface has one "
         "method. Dependency inversion: the rules depend on interfaces, not on Supabase or Paystack.")

# ================= 12. Double booking =================
s = content_slide("Two students, one bed: the database decides", "Correctness")
card(s, M, 1.55, 5.0, 5.2, "Race card")
badge(s, "FaUserGraduate", M + 0.45, 1.95, 0.75, "Student A", bg=INK)
badge(s, "FaUserGraduate", M + 3.8, 1.95, 0.75, "Student B", bg=INK)
label(s, "Ama", M + 0.2, 2.75, 1.25, size=13, color=INK, bold=True)
label(s, "Efua", M + 3.55, 2.75, 1.25, size=13, color=INK, bold=True)
label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, "Maria · Room 1 · Bed A", M + 1.3, 3.55, 2.4, 0.7, RED, WHITE, size=14, radius=0.1, name="Contested bed")
arrow(s, M + 0.85, 3.1, M + 1.6, 3.55, color=INK)
arrow(s, M + 4.15, 3.1, M + 3.4, 3.55, color=INK)
label(s, "same second", M + 1.3, 3.13, 2.4, italic=True)
badge(s, "FaCheck", M + 0.45, 4.6, 0.6, "Winner", bg=GREEN)
txt(s, "Ama gets the bed", M + 1.2, 4.6, 3.5, 0.6, size=15, bold=True, anchor=MSO_ANCHOR.MIDDLE)
badge(s, "FaTimes", M + 0.45, 5.4, 0.6, "Refused", bg=GREY)
txt(s, "Efua sees: “Someone else just took this bed. Choose another bed.”", M + 1.2, 5.35, 3.6, 0.75, size=14, color=GREY, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "We tested this with simultaneous requests: one wins every time.", M + 0.3, 6.2, 4.5, 0.4, size=12, italic=True, color=GREY)
defences = [("FaLock", "1  Lock the room", "Every request that gives out a bed locks that room first, so requests for one room happen one at a time. The same lock enforces single gender rooms."),
            ("FaFingerprint", "2  A unique index", "The database refuses to store two live bookings for one bed, even if a future code change has a bug."),
            ("FaShieldAlt", "3  No direct writes", "Students cannot edit tables. They can only call checked database functions, and row level security hides other students' data.")]
for i, (ic, head, body) in enumerate(defences):
    y = 1.55 + i * 1.75
    badge(s, ic, 6.05, y + 0.05, 0.7, head)
    txt(s, head, 7.0, y, 5.7, 0.4, size=18, bold=True)
    txt(s, body, 7.0, y + 0.45, 5.7, 1.15, size=14, color=GREY)
notes(s, "This is the non functional requirement we cared about most. If two students click the same bed in the same second, "
         "only one can win. We have three layers: the database locks the room, a unique index makes a double booking "
         "impossible to store, and students can only call checked functions, never write to tables. We tested it with "
         "simultaneous requests, and one wins every time.")

# ================= 13. SDGs =================
s = content_slide("Who gains, and which SDGs it serves", "Criterion 3 · SDG relevance")
sdgs = [("C5192D", "4", "Quality Education", "FaGraduationCap", "Students secure a bed near their lectures before term starts, so housing stress does not eat into study time."),
        ("00689D", "16", "Peace, Justice and Strong Institutions", "FaBalanceScale", "Target 16.5, reduce corruption: no cash to agents, every booking and payment is traceable in an audit log."),
        ("FD6925", "9", "Industry, Innovation and Infrastructure", "FaNetworkWired", "Digital infrastructure the university owns: live data, online payment, records the admin can export.")]
for i, (col, num, head, ic, body) in enumerate(sdgs):
    x, cw, y = M + i * 4.1, 3.85, 1.55
    card(s, x, y, cw, 3.5, "SDG card " + num)
    label_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, "SDG " + num, x + 0.3, y + 0.3, 1.35, 0.65, col, WHITE, size=18, radius=0.1, name="SDG badge " + num)
    p = s.shapes.add_picture(str(ASSETS / "icons" / (ic + ".png")), Inches(x + cw - 0.95), Inches(y + 0.32), Inches(0.6), Inches(0.6))
    p.name = "SDG icon " + num
    txt(s, head, x + 0.3, y + 1.1, cw - 0.6, 0.7, size=17, bold=True)
    txt(s, body, x + 0.3, y + 1.85, cw - 0.6, 1.5, size=14, color=GREY)
for i, (who, gain) in enumerate([("Students", "See free beds, book from a phone, get proof of payment"),
                                 ("Hostel managers", "Check students in by token, no paper receipts"),
                                 ("Administration", "Payment reports in Excel and PDF in one click")]):
    x = M + i * 4.1
    txt(s, who, x, 5.35, 3.85, 0.4, size=16, bold=True, color=RED)
    txt(s, gain, x, 5.75, 3.85, 0.8, size=14)
notes(s, "Criterion 3, relevance. The strongest SDG link is 16, target 16.5, reducing corruption: no cash changes hands with "
         "agents, and every booking and payment leaves a trace. It supports SDG 4, because students secure housing near "
         "lectures without the stress, and SDG 9 as digital infrastructure the university owns. Each user group gains "
         "something concrete.")

# ================= 14. Closing =================
s = content_slide("What is not finished yet, and what comes next", dark=True)
txt(s, "Technical debt we admit (SATD)", M, 1.5, 6.4, 0.45, size=18, bold=True, color=GOLD)
txt(s, x=M, y=2.05, w=6.4, h=4.1, **bullets([
    "The whole site is one large HTML file; it should be split into modules",
    "The live Paystack checkout is not yet behind the PaymentGateway interface",
    "Staff pages and problem reports still run only in the demo",
    "Real room photos and map pins for both hostels are missing",
    "Automatic admission records sync needs IT approval for SharePoint access",
], size=15, color=WHITE, space=9))
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 7.55, 1.5, 5.18, 4.6, fill=RED, radius=0.14, name="Demo card")
txt(s, "Try it", 7.85, 1.75, 4.6, 0.45, size=18, bold=True, color=WHITE)
txt(s, "rendrstudiogh.github.io/RENDR/roomright", 7.85, 2.25, 4.6, 0.45, size=16, bold=True, color=WHITE)
txt(s, "Add ?demo=1 to the address for the demo with sample students and the simulated payment. No real money is ever taken in the demo.",
    7.85, 2.8, 4.6, 1.2, size=14, color=TINT)
txt(s, "Questions?", 7.85, 4.6, 4.6, 1.0, size=44, bold=True, font=HEAD, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
txt(s, NAMES, M, 6.45, 8, 0.35, size=13, color=MID, name="Group names")
notes(s, "To finish honestly, the technical debt we know about, which the course calls self admitted technical debt. The site "
         "is one large file. The live Paystack checkout still needs to move behind our gateway interface. Staff pages are demo "
         "only in live mode. Photos and map pins are missing, and the admissions sync needs IT approval. You can try it at "
         "this address, and add question mark demo equals 1 for the demo. Thank you. Questions?")

prs.core_properties.title = "RoomRight: hostel booking for Lancaster University Ghana"
prs.core_properties.subject = "GHSCC.211 Software Design group project"
prs.core_properties.author = "RoomRight project team"
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
