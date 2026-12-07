"""The spoken script for the RoomRight presentation.

One entry per slide. build_deck.py puts it in the speaker notes; build_script.py prints it as a Word file.
Times add up to about 9 minutes 40 seconds, leaving a little room inside a 10 minute slot.
Parts are a suggestion for splitting the talk between group members.
"""

SLIDES = [
    dict(part=1, time=30, title="RoomRight",
         say="Good morning. Lancaster University Ghana has two hostels on campus, Maria and Camille. "
             "Behind me is every window in both buildings. Count them and you get 87, and each one is a real bed. "
             "The white ones are free today. Our project, RoomRight, is about one simple promise: "
             "your exact bed, locked in. In the next ten minutes we will show you how we designed it, "
             "using the methods from this course.",
         do="Pause on the building for a second before you speak. Point at one white window."),
    dict(part=1, time=50, title="Meet Ama",
         say="Meet Ama. She is a fresher, she has just been admitted, and she needs a bed in Maria. "
             "Today, that goes one of four ways. She joins a queue at the office with everyone else. "
             "Or someone on WhatsApp offers her a bed, takes a deposit, and the bed was never his. "
             "Or she gets a bed that was also promised to someone else, which makes for an awkward first night. "
             "And even when she pays, her proof is a photo of a bank slip that someone checks by hand. "
             "That is our problem definition: with only 87 beds, students need to trust that the bed they paid for is really theirs.",
         do="Criterion 0. Keep it light on the WhatsApp agent line; it usually gets a laugh."),
    dict(part=1, time=50, title="What Ama does instead",
         say="Here is what Ama does with RoomRight. She signs up, and her ID is checked against the admission records, so only real students get in. "
             "She picks her exact room and bed on a live map. Free beds are outlined in red, and rooms for the other gender are greyed out. "
             "When she picks one, it is held for her for 15 days while she pays. "
             "The price is shown in full before she pays, including a 3 percent service fee. "
             "After payment she gets an invoice and a booking token with a QR code, which the hostel manager scans at the door. "
             "No queue, no agent, no double booking. That is our innovation.",
         do="Criteria 1 and 2. Point at the bed chooser, then at the payment screen. Mention the demo banner: no real money in the demo."),
    dict(part=2, time=40, title="Process model",
         say="How did we build it? Not with waterfall. Our client changed the brief three times: we started with 6 requirements, "
             "then got 9 more, then 14 more. If we had written a fixed specification first, it would have been out of date before we wrote any code. "
             "So we used incremental delivery with prototyping, as Sommerville describes it. We built a working prototype, the client used it, "
             "and their feedback became the next increment. We wrote requirements as user stories with acceptance tests, like this one from round 3.",
         do="Read the user story aloud, slowly."),
    dict(part=2, time=40, title="Requirements",
         say="Those 29 requirements fall into the three kinds we learned. Functional requirements say what the system does, like reserving a bed or exporting payments. "
             "Non functional requirements say how well, and our most important one is here: no double booking, even when two students click at the same moment. "
             "Domain requirements come from the university itself: rooms are single gender, Maria has rooms 1 to 19, Camille has rooms 20 to 42, "
             "and applicants must be 18 or older.",
         do="Point to the middle column when you say 'how well'. We come back to that requirement on slide 13."),
    dict(part=2, time=35, title="Use case diagram",
         say="This is our use case diagram. There are five actors. Students sign up, apply, reserve, pay, join the waiting list and report problems. "
             "The hostel manager checks students in and manages rooms. The administrator exports payments and imports admission records. "
             "And there are two external systems: Paystack, which takes the money, and the admission records, which sign up is checked against.",
         do="Trace one line from Student to 'Pay for the bed', then to Paystack."),
    dict(part=3, time=45, title="Architecture",
         say="Now the architecture. RoomRight is client and server. In the browser, the code is layered: screens on top, then the domain layer, which holds the rules. "
             "The important idea is the dependency rule from Clean Architecture. The domain only knows two interfaces it owns: a booking repository and a payment gateway. "
             "Adapters plug in underneath. In the demo, bookings are stored in the browser. In live mode, they go to our Supabase database. "
             "Switching between them is one line at start up. The rules never change. And the database is the source of truth: the browser asks, the server decides who gets a bed.",
         do="Use your hands: 'swap the plug, keep the rules'."),
    dict(part=3, time=40, title="Sequence diagram",
         say="This sequence diagram follows the four seconds between Ama's click and her key. She picks a bed. The website asks the database to reserve it. "
             "The database locks that room, checks the gender rule and that the bed is free, then holds it for 15 days. "
             "When she pays, the price comes from the server, never from the browser. The gateway confirms the payment, "
             "and the server checks the amount matches before it marks the bed as paid and issues her invoice and token. "
             "That check in step 7 is why nobody can pay less than the real price.",
         do="Follow the arrows with a pointer, top to bottom."),
    dict(part=3, time=35, title="State diagram",
         say="An application can only be in one of five states. Applied, then Reserved when a bed is held, then Paid, then Checked in. "
             "The red arrow is the 15 day rule. If Ama does not pay in time, her application falls back to Applied, the bed goes back on offer, "
             "and the next student on the waiting list is told. In the code this is the State pattern: every state lists the moves it allows, "
             "so a jump from Applied straight to Paid throws an error instead of corrupting a booking.",
         do="Tap the red arrow when you say '15 day rule'."),
    dict(part=4, time=45, title="Class diagram",
         say="Four design patterns do the heavy lifting. Strategy: Checkout pays through any payment gateway, just like the mobile money and card example in the Strategy lecture. "
             "Today that is the demo gateway; Paystack is next. State, which you just saw. Observer: after every booking change, three observers react. "
             "One tells the waiting list, one saves, one refreshes the screen, and the booking code does not know any of them exist. "
             "And Repository: the same booking code works with the browser store or the live database.",
         do="Point at each of the four zones in turn: top left, top right, bottom left, bottom right."),
    dict(part=4, time=35, title="SOLID",
         say="We said we would follow SOLID, so here are the receipts. Single responsibility: the fee calculator only does money. "
             "Open closed: a new way to pay is a new class, and Checkout is not edited. Liskov: the two repositories swap without anyone noticing. "
             "Interface segregation: a payment gateway needs exactly one method. And dependency inversion: our rules depend on interfaces, not on Supabase or Paystack.",
         do="One letter per breath. Do not read the right column word for word."),
    dict(part=4, time=20, title="Audience question",
         say="Quick question for the room. Ama and her friend Efua both tap Room 1, Bed A in the same second. Who gets it? "
             "Hands up for A, Ama. B, Efua. C, both of them. D, nobody, the server crashes.",
         do="Actually wait for hands. Count roughly. Then click to the next slide."),
    dict(part=4, time=45, title="Answer: the database decides",
         say="The answer is whoever the database locks first, and never both. That was our most important non functional requirement, so we built three layers of defence. "
             "First, every request that gives out a bed locks that room, so requests for one room happen one at a time. "
             "Second, a unique index in the database refuses to store two live bookings for one bed, even if a future code change has a bug. "
             "Third, students cannot edit tables directly; they can only call checked database functions. "
             "We tested it with simultaneous requests, and one wins every time. Efua sees a clear message and picks another bed.",
         do="If most of the room picked C, say so: 'that is the bug most booking systems have'."),
    dict(part=5, time=35, title="SDGs and relevance",
         say="Why does this matter beyond our campus? Our strongest link is SDG 16, target 16.5, reducing corruption: no cash goes to agents, "
             "and every booking and payment leaves a trace. It supports SDG 4, quality education, because students secure housing near their lectures without the stress. "
             "And SDG 9, because it is digital infrastructure the university owns. Students, hostel managers and the administration each get something concrete.",
         do="Criterion 3. Name the three user groups along the bottom."),
    dict(part=5, time=35, title="Technical debt",
         say="We want to be honest about what is not finished. The course calls this self admitted technical debt. "
             "The site is one large HTML file and should be split into modules. The live Paystack checkout still needs to move behind our payment gateway interface. "
             "Staff pages only run in the demo. We still need real room photos and map pins, and the automatic admissions sync needs IT approval. "
             "Each of these has a clear next step, on the right.",
         do="Say this confidently. Naming your own debt is stronger than having it found."),
    dict(part=5, time=20, title="Questions",
         say="Every bed booked, and none of them twice. You can try it yourself at the address on screen. Add question mark demo equals 1 to use the demo, "
             "with sample students and a simulated payment, so no real money is involved. Thank you. We are happy to take your questions.",
         do="Leave this slide up during questions."),
]

# Likely questions, with short answers. Printed at the end of the script.
QA = [
    ("Why is there a 3% service fee when the client first asked for no extra fees?",
     "The payment guide we were given asks for it. The fee is shown before the student pays, and the server works out the amount, so the browser cannot change it."),
    ("What stops two students booking the same bed?",
     "Three layers: a room lock, a unique index in the database, and no direct writes to tables. We tested simultaneous requests and one wins every time."),
    ("Where is your data flow diagram?",
     "Our use case and sequence diagrams cover the same flows: who sends what to whom, and where the data is stored. A context DFD is on our list."),
    ("Why Supabase and not your own server?",
     "It gives us Postgres with row level security, realtime updates and secure functions without running a server ourselves. The rules live in the database, where they are hardest to bypass."),
    ("Is any real money taken in the demo?",
     "No. The demo gateway never asks for card details, mobile money numbers, PINs or OTPs, and every demo invoice is marked DEMO."),
    ("Why is the site one large file?",
     "It started as a fast prototype for client feedback. We list it as technical debt; the next step is to split it into modules."),
]

TOTAL_SECONDS = sum(s["time"] for s in SLIDES)
