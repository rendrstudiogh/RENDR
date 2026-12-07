"""Build the printable presenter script (RoomRight_script.docx) from script_text.py.

Run: python3 build_script.py
The same SAY / DO text is in the speaker notes of RoomRight_GHSCC211.pptx,
so editing script_text.py and rebuilding both files keeps them in step.
"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

from script_text import SLIDES, QA, TOTAL_SECONDS

HERE = Path(__file__).parent
OUT = HERE / "RoomRight_script.docx"

RED, INK, GREY = RGBColor(0xB5, 0x12, 0x1B), RGBColor(0x1C, 0x1A, 0x1F), RGBColor(0x55, 0x53, 0x5C)
PARTS = {
    1: "The problem and Ama's story",
    2: "Process and requirements",
    3: "Architecture and UML",
    4: "Patterns, principles and the quiz",
    5: "Impact, honesty and close",
}


def mmss(sec):
    return f"{sec // 60}:{sec % 60:02d}"


def shade(cell, hex_fill):
    tc = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc.append(shd)


def run(p, text, size=11, bold=False, italic=False, color=INK, font=None):
    r = p.add_run(text)
    r.font.size, r.bold, r.italic, r.font.color.rgb = Pt(size), bold, italic, color
    if font:
        r.font.name = font
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font)
    return r


doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2)
base = doc.styles["Normal"]
base.font.name, base.font.size = "Calibri", Pt(11)
for lvl in (1, 2):
    st = doc.styles[f"Heading {lvl}"]
    st.font.name, st.font.color.rgb = "Cambria", RED if lvl == 1 else INK
    st.font.size = Pt(20 if lvl == 1 else 14)

# ---------- cover ----------
p = doc.add_paragraph()
run(p, "GHSCC.211 SOFTWARE DESIGN  ·  GROUP PROJECT", 9, bold=True, color=RED, font="Courier New")
p = doc.add_paragraph()
run(p, "RoomRight: presenter script", 26, bold=True, font="Cambria")
p = doc.add_paragraph()
run(p, f"16 slides, about {TOTAL_SECONDS // 60} minutes. Each slide has what to SAY (word for word, "
       "or close to it) and what to DO (clicks, pauses, gestures). The same text is in the PowerPoint "
       "speaker notes, so Presenter View shows it on the laptop.", 11, color=GREY)

doc.add_heading("Running order", level=2)
t = doc.add_table(rows=1, cols=5)
t.style = "Table Grid"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for c, h in zip(t.rows[0].cells, ["Part", "Topic", "Slides", "Time", "Speaker"]):
    c.text = ""
    run(c.paragraphs[0], h, 10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    shade(c, "B5121B")
clock = 0
for part, topic in PARTS.items():
    nums = [i + 1 for i, s in enumerate(SLIDES) if s["part"] == part]
    secs = sum(SLIDES[i - 1]["time"] for i in nums)
    row = t.add_row().cells
    vals = [str(part), topic, f"{nums[0]} to {nums[-1]}", f"{mmss(clock)} to {mmss(clock + secs)}", "[Name]"]
    for c, v in zip(row, vals):
        c.text = ""
        run(c.paragraphs[0], v, 10)
    clock += secs
t.autofit = False
for i, w in enumerate((1.2, 6.2, 2.0, 3.0, 3.2)):
    t.columns[i].width = Cm(w)
    for c in t.columns[i].cells:
        c.width = Cm(w)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
run(p, "Before you go up: ", 11, bold=True)
run(p, "open the live site on the laptop with ?demo=1 in a second tab, put the deck in Presenter View, "
       "and agree who clicks. Hand over between parts by saying the next person's name and the next "
       "topic, for example \"Kofi will show you how it is built.\"", 11)

# ---------- slides ----------
clock = 0
current_part = None
for n, s in enumerate(SLIDES, start=1):
    if s["part"] != current_part:
        current_part = s["part"]
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        doc.add_heading(f"Part {current_part}: {PARTS[current_part]}", level=1)
        p = doc.add_paragraph()
        run(p, "Speaker: [Name]", 10, italic=True, color=GREY)
    h = doc.add_heading(level=2)
    run(h, f"Slide {n:02d}  ", 14, bold=True, color=RED, font="Cambria")
    run(h, s["title"], 14, bold=True, font="Cambria")
    p = doc.add_paragraph()
    run(p, f"{mmss(clock)} to {mmss(clock + s['time'])}  ·  about {s['time']} seconds", 9, color=GREY, font="Courier New")
    clock += s["time"]
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    run(p, "SAY  ", 10, bold=True, color=RED, font="Courier New")
    run(p, s["say"], 11.5)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_after = Pt(12)
    run(p, "DO  ", 10, bold=True, color=GREY, font="Courier New")
    run(p, s["do"], 10.5, italic=True, color=GREY)

# ---------- Q&A ----------
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
doc.add_heading("Questions we expect, and short answers", level=1)
p = doc.add_paragraph()
run(p, "Answer in two sentences, then stop. If you do not know, say what you would check and how.", 10.5, italic=True, color=GREY)
for q, a in QA:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    run(p, "Q  ", 10, bold=True, color=RED, font="Courier New")
    run(p, q, 11.5, bold=True)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    run(p, a, 11)

doc.core_properties.title = "RoomRight presenter script"
doc.save(OUT)

# guard: no em or en dashes anywhere in generated text
text = "\n".join(pp.text for pp in Document(OUT).paragraphs)
assert "—" not in text and "–" not in text, "dash found in script"
print("saved", OUT, "slides:", len(SLIDES), "total", mmss(clock))
