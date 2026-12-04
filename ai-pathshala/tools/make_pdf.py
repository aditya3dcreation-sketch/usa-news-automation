"""Lead magnet: '50 Ready-to-Use ChatGPT Prompts' PDF (RTCF format). usage: python make_pdf.py <out.pdf>"""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

D = "/usr/share/fonts/truetype/dejavu/"
for n, f in [("I", "DejaVuSans"), ("IB", "DejaVuSans-Bold"), ("IX", "DejaVuSans-Bold")]:
    pdfmetrics.registerFont(TTFont(n, D + f + ".ttf"))

BG, Y, V, M, P, G = (HexColor(c) for c in ["#0B0D1F", "#FFD84D", "#7C5CFF", "#3CF2B0", "#FF7AB8", "#9AA3C7"])
W, H = A4

CATS = {
 "Instagram & Content": [
  ("Expert Instagram strategist", "Mere [niche] page ke liye 7 din ka content calendar banao", "Audience: [age/city], goal: followers badhana", "Table: Day | Reel idea | Hook | CTA"),
  ("Viral reel scriptwriter", "[topic] par 30-second reel script likho", "Hinglish audience, pehle 2 sec me strong hook", "Hook / Scene-by-scene script / Caption / 10 hashtags"),
  ("Copywriter jo scroll rok deta hai", "[topic] ke liye 10 reel hooks do", "Curiosity + fear-of-missing-out style", "Numbered list, har hook 10 words se kam"),
  ("Instagram caption expert", "Is post ke liye caption likho: [post detail]", "Tone: friendly, emojis kam", "3 options, har ek me CTA"),
  ("Carousel designer", "[topic] par 8-slide carousel ka text banao", "Beginners ke liye, simple language", "Slide 1 hook ... Slide 8 CTA"),
  ("YouTube SEO expert", "[video topic] ke liye title, description, tags do", "Hindi/Hinglish search intent", "5 titles + 150-word description + 15 tags"),
  ("Content repurposing expert", "Is long text ko 5 short posts me todo: [text]", "Platforms: Instagram, LinkedIn, X", "Platform-wise posts"),
  ("Comment-reply manager", "In comments ke engaging replies likho: [comments]", "Brand voice: helpful, witty", "Comment -> Reply table"),
  ("Personal brand coach", "Meri Instagram bio 5 tarah se likho", "Main [kaam] karta hoon, [audience] ki help karta hoon", "5 bios, 150 characters ke andar"),
  ("Trend researcher", "[niche] me abhi kaunse content angles chal sakte hain?", "Indian audience 2026", "10 angles + kyun kaam karega"),
 ],
 "Business & Selling": [
  ("Sales copywriter", "Mere product [product] ka sales page likho", "Customer pain: [pain], price: [price]", "Headline / Problem / Solution / Benefits / FAQ / CTA"),
  ("WhatsApp marketing expert", "Product launch ke liye 5 broadcast messages", "Audience pehle se interested hai", "Day-wise messages, 60 words max"),
  ("Pricing consultant", "Mere [service] ke liye 3 pricing packages banao", "Competitors [price range] lete hain", "Table: Basic | Pro | Premium"),
  ("Customer support head", "Is complaint ka polite reply likho: [complaint]", "Customer gussa hai, refund nahi dena", "Short reply + solution options"),
  ("Business idea validator", "Is idea ke pros/cons batao: [idea]", "Budget [amount], city [city]", "SWOT table + 3 next steps"),
  ("DM sales closer", "Interested lead ko follow-up DM script do", "Lead ne price pucha, reply nahi kiya", "3 follow-ups, 2 din ke gap par"),
  ("Offer creator", "Mere [product] ke liye irresistible offer banao", "Bonuses add karo, urgency ke saath", "Offer stack list + final price"),
  ("Email marketer", "5-email welcome sequence likho", "Free PDF download karne wale leads", "Subject + body, har email 120 words"),
  ("Brand namer", "Mere [business] ke liye 20 brand names do", "Short, yaad rehne wale, .com friendly", "Name + meaning table"),
  ("Market researcher", "[niche] ke target customer ki persona banao", "India, age [range]", "Demographics / Pains / Desires / Objections"),
 ],
 "Study & Career": [
  ("Expert teacher", "[topic] ko 10 saal ke bachche jaisa samjhao", "Main beginner hoon", "Simple explanation + 1 example + 3 quiz questions"),
  ("Exam coach", "[exam] ke liye 30-din ka study plan banao", "Roz 3 ghante free hain", "Day-wise table"),
  ("HR recruiter", "Mera resume [role] ke liye improve karo: [resume]", "Fresher / [X] saal experience", "Improved bullet points + missing skills"),
  ("Interview panel", "[role] ke 10 interview questions puchho, ek-ek karke", "Mera jawab sunke feedback do", "Question -> mera answer -> feedback"),
  ("Note-maker", "Is chapter ke short notes banao: [text]", "Revision ke liye", "Bullet points + key terms bold"),
  ("Career counsellor", "Meri skills ke hisaab se 5 career options do: [skills]", "Salary aur growth bhi batao", "Table: Career | Skills needed | Salary range"),
  ("Language tutor", "Mujhe roz 10 English words sikhao", "Spoken English improve karni hai", "Word | Meaning (Hindi) | Example sentence"),
  ("LinkedIn expert", "Mere LinkedIn headline + about likho", "Role: [role], achievements: [x]", "3 headlines + 200-word about"),
  ("Cover letter writer", "[company] ke [role] ke liye cover letter", "Meri top 3 strengths: [x]", "250 words, professional"),
  ("Mentor", "Mujhe [skill] 60 din me seekhna hai, roadmap do", "Free resources prefer karunga", "Week-wise roadmap + resources"),
 ],
 "Productivity & Life": [
  ("Productivity coach", "Mera daily routine optimize karo: [routine]", "Kaam + gym + side hustle", "Time-block schedule"),
  ("Financial advisor (educational)", "₹[salary] salary ka monthly budget banao", "Rent [x], EMI [y]", "50/30/20 style table"),
  ("Fitness trainer", "Ghar par 20-min workout plan do", "No equipment, beginner", "Exercise | Reps | Rest"),
  ("Nutritionist (general advice)", "Veg Indian diet plan banao", "Goal: [goal], budget friendly", "Breakfast / Lunch / Snacks / Dinner"),
  ("Travel planner", "[city] ka 3-din trip plan", "Budget [amount], 2 log", "Day-wise itinerary + cost"),
  ("Decision coach", "Mujhe [A] aur [B] me choose karne me help karo", "Meri priorities: [x]", "Comparison table + recommendation"),
  ("Email writer", "Boss ko leave ke liye email likho", "Reason: [reason], dates: [dates]", "Short, polite email"),
  ("Habit coach", "[habit] banane ke liye 21-din challenge banao", "Main jaldi bore ho jata hoon", "Daily tasks + reward system"),
  ("Meeting summariser", "In notes ka summary + action items: [notes]", "Team ko bhejna hai", "Summary / Decisions / Action items with owner"),
  ("Gift planner", "[person] ke liye 10 gift ideas", "Budget [amount], interests [x]", "Gift | Kyun | Approx price"),
 ],
 "AI Power Moves": [
  ("Prompt engineer", "Is prompt ko better banao: [prompt]", "Output zyada specific chahiye", "Improved prompt + kya badla"),
  ("Critical reviewer", "Mere is content me galtiyan dhoondo: [content]", "Brutally honest raho", "Issue | Kyun problem hai | Fix"),
  ("Socratic tutor", "Mujhe [topic] seedha answer mat do, sawal puchh ke sikhao", "Main khud sochna chahta hoon", "Ek time pe ek sawal"),
  ("Image prompt artist", "[idea] ke liye AI image prompt likho", "Style: cinematic, 9:16", "3 detailed prompts"),
  ("Excel/Sheets expert", "Mujhe formula do jo [kaam] kare", "Data columns: [columns]", "Formula + step-by-step explanation"),
  ("Translator + localiser", "Is text ko natural Hinglish me likho: [text]", "Instagram audience", "Translated text only"),
  ("Summariser", "Is article/video transcript ka summary do: [text]", "2 minute me padhna hai", "5 bullets + 1 line takeaway"),
  ("Role-play partner", "Tum mere [client] bano, main pitch practice karunga", "Client tough hai, objections do", "Conversation, ek message at a time"),
  ("Idea generator", "[goal] ke 20 creative ideas do", "Low budget, quick start", "Ideas ranked by effort vs impact"),
  ("Chain-of-prompts planner", "[bada kaam] ko chhote prompts me todo", "Main ChatGPT ke saath step-by-step karunga", "Numbered prompt sequence"),
 ],
}
CC = [Y, M, V, P, Y]

c = canvas.Canvas(sys.argv[1], pagesize=A4)
c.setTitle("50 Ready-to-Use ChatGPT Prompts - AI Pathshala")

def bgfill():
    c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1)

# cover
bgfill()
c.setFillColor(V); c.circle(W * .85, H * .85, 180, stroke=0, fill=1)
c.setFillColor(HexColor("#2A1B6B")); c.circle(W * .1, H * .2, 140, stroke=0, fill=1)
c.setFillColor(Y); c.roundRect(50, H - 120, 110, 32, 16, stroke=0, fill=1)
c.setFillColor(BG); c.setFont("IX", 14); c.drawCentredString(105, H - 109, "FREE PDF")
c.setFillColor(white); c.setFont("IX", 140); c.drawString(50, H - 300, "50")
c.setFont("IX", 44); c.drawString(50, H - 360, "Ready-to-Use")
c.setFillColor(Y); c.drawString(50, H - 410, "ChatGPT Prompts")
c.setFillColor(G); c.setFont("I", 16); c.drawString(50, H - 450, "RTCF formula ke saath — copy, paste, [brackets] bharo, done.")
y = H - 540
for L, word, col, d in [("R", "ROLE", Y, "ChatGPT kaun hai"), ("T", "TASK", M, "Karna kya hai"), ("C", "CONTEXT", V, "Tumhari situation"), ("F", "FORMAT", P, "Jawab kis shape me")]:
    c.setFillColor(col); c.roundRect(50, y - 8, 44, 44, 10, stroke=0, fill=1)
    c.setFillColor(BG); c.setFont("IX", 26); c.drawCentredString(72, y + 4, L)
    c.setFillColor(white); c.setFont("IB", 20); c.drawString(110, y + 12, word)
    c.setFillColor(G); c.setFont("I", 13); c.drawString(110, y - 6, d)
    y -= 62
c.setFillColor(G); c.setFont("I", 12); c.drawString(50, 50, "AI Pathshala  ·  Day 01 bonus  ·  Share karo, par sell mat karo :)")
c.showPage()

# how-to page
bgfill()
c.setFillColor(white); c.setFont("IX", 30); c.drawString(50, H - 90, "Kaise use karein?")
steps = ["Category choose karo aur prompt copy karo.",
         "[Brackets] wali jagah apni details bharo — jitni detail, utna better jawab.",
         "ChatGPT / Gemini / Claude — kisi bhi AI me paste karo.",
         "Jawab pasand na aaye? Likho: \"Isse aur specific/short/funny banao.\"",
         "Achha prompt mile toh save kar lo — yahi tumhari prompt library hai."]
y = H - 150
for i, s in enumerate(steps):
    c.setFillColor(Y); c.circle(66, y + 5, 15, stroke=0, fill=1)
    c.setFillColor(BG); c.setFont("IX", 14); c.drawCentredString(66, y, str(i + 1))
    c.setFillColor(white); c.setFont("I", 14)
    for j, l in enumerate(simpleSplit(s, "I", 14, W - 160)): c.drawString(95, y - j * 18, l)
    y -= 55
c.setFillColor(HexColor("#161A35")); c.roundRect(50, y - 170, W - 100, 160, 14, stroke=0, fill=1)
c.setFillColor(M); c.setFont("IB", 13); c.drawString(70, y - 35, "EXAMPLE (Reel se):")
ex = "Tum ek expert digital marketer ho. Mere liye 5 Instagram Reel ideas banao. Mera page fitness par hai aur meri audience college students hain. Table me do — hook, script aur caption ke saath."
c.setFillColor(white); c.setFont("I", 14)
for j, l in enumerate(simpleSplit(ex, "I", 14, W - 150)): c.drawString(70, y - 60 - j * 20, l)
c.showPage()

# prompts
num = 1
for ci, (cat, items) in enumerate(CATS.items()):
    for half in (items[:5], items[5:]):
        bgfill()
        c.setFillColor(CC[ci]); c.roundRect(50, H - 80, 8, 32, 4, stroke=0, fill=1)
        c.setFillColor(white); c.setFont("IX", 24); c.drawString(70, H - 74, cat)
        y = H - 120
        for role, task, ctx, fmt in half:
            text = f"Tum ek {role} ho. {task}. Context: {ctx}. Format: {fmt}."
            lines = simpleSplit(text, "I", 12.5, W - 170)
            h = 30 + len(lines) * 17
            c.setFillColor(HexColor("#161A35")); c.roundRect(50, y - h, W - 100, h, 12, stroke=0, fill=1)
            c.setFillColor(CC[ci]); c.setFont("IX", 13); c.drawString(66, y - 22, f"#{num:02d}")
            c.setFillColor(white); c.setFont("I", 12.5)
            for j, l in enumerate(lines): c.drawString(110, y - 22 - j * 17, l)
            y -= h + 16; num += 1
        c.setFillColor(G); c.setFont("I", 10); c.drawRightString(W - 50, 30, "AI Pathshala · Follow karo daily AI lessons ke liye")
        c.showPage()

# upsell page
bgfill()
c.setFillColor(Y); c.setFont("IX", 34); c.drawString(50, H - 110, "Ye sirf shuruaat hai.")
c.setFillColor(white); c.setFont("I", 15)
for j, l in enumerate(simpleSplit("Agar ye 50 prompts kaam aaye, toh [PAID PRODUCT NAME] dekho — 500+ prompts, ready templates aur step-by-step video lessons, jo tumhe AI se kaam 10x fast karna sikhayenge.", "I", 15, W - 100)):
    c.drawString(50, H - 160 - j * 22, l)
c.setFillColor(M); c.roundRect(50, H - 330, 300, 56, 28, stroke=0, fill=1)
c.setFillColor(BG); c.setFont("IX", 18); c.drawCentredString(200, H - 308, "[YOUR LINK HERE]")
c.setFillColor(G); c.setFont("I", 13); c.drawString(50, H - 380, "Daily AI lessons ke liye AI Pathshala follow karna mat bhoolna.")
c.save()
print("pdf ok,", num - 1, "prompts")
