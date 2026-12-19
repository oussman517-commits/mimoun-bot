import os, random, subprocess, textwrap, math, requests
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 12
OUT = "videos"
os.makedirs(OUT, exist_ok=True)

# Each story is a full 2+ minute Darija story.
# Scene = (background, expression, spoken line)
STORIES = [
    {
        "title": "ميمون والثلاجة في الليل",
        "caption": "ميمون والثلاجة في الليل 😹 قصة كاملة #ميمون #المغرب #ضحك #fyp",
        "scenes": [
            ("bedroom", "sleepy", "في واحد الليلة، ميمون كان ناعس وكيحلم براسو غني، عندو دار كبيرة وطوموبيل وكلشي."),
            ("bedroom", "shocked", "وفجأة، كرشو دارت واحد الصوت قوي، بحال إلا فيها شي واحد كيضرب الطبل وكيقول ليه فيق."),
            ("home", "normal", "ميمون حل عينيه وقال: صافي، غير غادي نمشي للكوزينة، نشرب غير الما ونرجع ننعس."),
            ("home", "sleepy", "لبس صندالتو بالمقلوب، وبقى غادي في الظلام وكيضرب في الكراسا وكيقول ليهم سمحوا ليا."),
            ("kitchen", "happy", "ولكن ملي وصل للكوزينة، شاف الثلاجة كتلمع في الظلام، بحال إلا كتقول ليه: أجي عندي."),
            ("kitchen", "thinking", "وقف قدامها وقال: أنا ما جيتش ناكل، أنا غير جيت نسلم عليك ونمشي في حالي."),
            ("kitchen", "shocked", "حل الثلاجة بشوية، ولقى فيها غير نص ليمونة، وقرعة ديال الما، وشي حاجة ما عرفهاش."),
            ("kitchen", "sad", "قال: واش هادي ثلاجة ولا متحف؟ كلشي قديم، وكلشي كيتسنى شي واحد يرميه."),
            ("kitchen", "normal", "من بعد شاف واحد الطبسيل مغطي، وقلبو بدا يضرب، وقال: يمكن هادي هي المفاجأة."),
            ("kitchen", "happy", "حل الطبسيل ولقى فيه الدجاج محمر، والبطاطا، وحتى الزيتون، بحال وليمة ديال العرس."),
            ("kitchen", "thinking", "قال: غادي ناكل غير طرف صغير، غير باش ما يبقاش الطبسيل بوحدو في الثلاجة."),
            ("kitchen", "laugh", "الطرف الصغير جاب خوه، وخوه جاب صحابو، وفي خمسة دقايق الطبسيل ولى خاوي."),
            ("home", "shocked", "وفجأة سمع صوت ماما من البيت: شكون اللي في الكوزينة في هاد الوقت؟"),
            ("kitchen", "shocked", "ميمون تجمد في بلاصتو، والفم عامر، وما قدرش يجاوب، غير بقى كيشوف في الباب."),
            ("kitchen", "sad", "ماما دخلت، شافت الطبسيل خاوي، وقالت: هاد الدجاج كان غادي يكون غدا ديال غدا."),
            ("kitchen", "sad", "ميمون قال ليها: سمحي ليا ماما، أنا غير كنت كنحرس الطبسيل، وهو اللي هجم عليا."),
            ("bedroom", "laugh", "ميمون رجع لفراشو شبعان، وقال: الدايت غادي يبدا غدا، ولكن الثلاجة هي اللي بدات معايا."),
        ],
    },
    {
        "title": "ميمون في السوق مع ماما",
        "caption": "ميمون مشى للسوق مع ماما 😹 #ميمون #المغرب #السوق #ضحك #fyp",
        "scenes": [
            ("home", "happy", "واحد النهار ماما قالت لميمون: غادي نمشيو للسوق، غير نجيبو الخضرة ونرجعو بالزربة."),
            ("street", "normal", "ميمون لبس حوايجو وقال: اليوم غادي نكون سريع، ما غاديش نتعطل حتى دقيقة وحدة."),
            ("market", "shocked", "ولكن ملي وصلو للسوق، لقاو الناس بزاف، والصداع بزاف، وكلشي كيغوت على الثمن."),
            ("market", "normal", "ماما وقفات عند مول الطماطم وقالت ليه: شحال هادي؟ قال ليها واحد الثمن غالي بزاف."),
            ("market", "angry", "ماما قالت ليه: واش كتبيع الطماطم ولا الذهب؟ نقص شوية، الله يرحم الوالدين."),
            ("market", "laugh", "البائع ضحك ونقص الثمن، وميمون قال: ماما عندها قوة خارقة في المفاوضة."),
            ("market", "normal", "من بعد مشاو عند مول البطاطا، وماما بدات كتقلب كل حبة بحال إلا كتختار الألماس."),
            ("market", "sleepy", "ميمون بقى واقف، والشمس سخونة، وكيقول في راسو: فوقاش غادي نساليو هاد الشي؟"),
            ("market", "happy", "فجأة شاف مول العصير، وقلبو قال ليه: هادا هو الحل، كاس ديال الليمون يبرد عليك."),
            ("market", "sad", "قال لماما: بغيت عصير. قالت ليه: صبر، مازال عندنا البصلة والثوم والربيع."),
            ("market", "normal", "مشاو عند مول الربيع، وماما خدات القزبور والمعدنوس والنعناع، وكلشي غير بدرهم."),
            ("market", "shocked", "ميمون شاف السلة ولات عامرة، وقال: واش جينا نجيبو الخضرة ولا غادي نفتحو حانوت؟"),
            ("street", "sad", "عطاتو ماما جوج سلات ثقال، وبقى غادي وكيتمايل بحال إلا هاز الدار كاملة."),
            ("street", "normal", "في الطريق شاف صحابو في القهوة، ودار راسو ما شافهمش باش ما يضحكوش عليه."),
            ("cafe", "laugh", "صحابو عيطو ليه وقالو: أجي تشرب أتاي. قال ليهم: أنا في مهمة رسمية مع ماما."),
            ("home", "happy", "ملي وصلو للدار، ماما طيبات طاجين زوين، وميمون نسى التعب كامل في مرة وحدة."),
            ("home", "laugh", "قال لماما: المرة الجاية نمشيو للسوق، ولكن خاصنا نجيبو معانا كاميو صغير."),
        ],
    },
    {
        "title": "ميمون والمنبه",
        "caption": "ميمون والمنبه 😭⏰ شكون بحالو؟ #ميمون #المغرب #ضحك #fyp",
        "scenes": [
            ("bedroom", "sleepy", "كل ليلة ميمون كيقول: غدا غادي نفيق بكري، وغادي نبدا نهاري بنشاط وحيوية."),
            ("bedroom", "normal", "كيحط المنبه حدا راسو، وكيقول ليه: غدا فيقني في الوقت، وما ترحمنيش."),
            ("bedroom", "shocked", "في الصباح المنبه بدا كيغوت، وميمون قفز من الفراش بحال إلا وقعات شي مصيبة."),
            ("bedroom", "angry", "شاف الساعة ولقى الوقت بكري بزاف، وقال: شكون اللي دار هاد المنبه؟"),
            ("bedroom", "thinking", "من بعد تفكر بلي هو اللي دارو البارح، وبقى كيتخاصم مع راسو بوحدو."),
            ("bedroom", "sleepy", "قال: غير خمسة دقايق أخرى، وضغط على الزر ورجع تحت الغطا ينعس."),
            ("bedroom", "shocked", "الخمسة دقايق ولات ساعة، والهاتف ولى عامر بالمكالمات والميساجات."),
            ("home", "shocked", "قفز ولبس حوايجو بالزربة، ولبس تقاشر مختلفين، واحد كحل وواحد بيض."),
            ("kitchen", "normal", "دخل للكوزينة، شرب أتاي وهو واقف، وكل خبزة وهو كيجري."),
            ("street", "normal", "خرج للزنقة وكيجري، والناس كيشوفو فيه بحال إلا مشارك في سباق."),
            ("bus", "sad", "وصل للمحطة، وشاف الطوبيس كيمشي قدام عينيه، وبقى واقف مصدوم."),
            ("street", "angry", "قال: الطوبيس ديما كيجي ملي كنكون ما واجدش، وكيهرب ملي كنحتاجو."),
            ("cafe", "normal", "مشى للقهوة يستنى الطوبيس الجاي، وطلب قهوة باش يفيق مزيان."),
            ("cafe", "sleepy", "شرب القهوة وبقى نعسان، وقال: القهوة اليوم ما خداماش معايا."),
            ("cafe", "thinking", "بقى كيشوف في الناس اللي فايقين بكري، وقال: واش هادو ما كينعسوش بحالي؟"),
            ("bus", "happy", "جا الطوبيس الثاني، وركب ولقى بلاصة خاوية حدا الشرجم."),
            ("bus", "normal", "حط راسو على الشرجم، وبقى كيتفرج في الزناقي والناس غاديين لخدمتهم."),
            ("bus", "sleepy", "جلس وارتاح، وبقى كيشوف في الطريق، وعينيه بداو كيتسدو بشوية."),
            ("street", "shocked", "فاق ولقى راسو فات المحطة، ونزل كيجري وكيقول: المنبه هو السبب."),
            ("home", "sad", "ملي وصل للدار في العشية، كان عيان بزاف، وقال: النهار بدا غلط وكمل غلط."),
            ("bedroom", "laugh", "في الليل قال: غدا غادي نفيق بكري، وحط المنبه بعيد على الفراش."),
        ],
    },
]

DARK = (32, 28, 26)
SKIN = (198, 138, 96)
SKIN_LIGHT = (222, 164, 118)
HAIR = (25, 22, 22)
HOODIE = (31, 140, 84)
HOODIE_DARK = (22, 105, 63)
PANTS = (45, 55, 95)

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

_bg_cache = {}
def make_background(kind):
    if kind in _bg_cache:
        return _bg_cache[kind].copy()
    palettes = {
        "home": ((255, 214, 165), (255, 183, 140)),
        "kitchen": ((190, 242, 220), (150, 220, 200)),
        "bedroom": ((190, 190, 245), (140, 145, 220)),
        "street": ((135, 206, 250), (190, 230, 255)),
        "market": ((255, 225, 160), (255, 200, 130)),
        "cafe": ((255, 232, 200), (240, 205, 165)),
        "bus": ((150, 215, 255), (200, 235, 255)),
    }
    top, bottom = palettes.get(kind, palettes["home"])
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i]*(1-t) + bottom[i]*t) for i in range(3)))

    if kind == "home":
        d.rectangle((0, 1020, W, H), fill=(190, 130, 85))
        d.rounded_rectangle((35, 430, 165, 900), radius=18, fill=(150, 95, 60), outline=DARK, width=6)
        d.ellipse((132, 650, 152, 670), fill=(255, 210, 80))
        d.rounded_rectangle((545, 430, 685, 590), radius=12, fill=(255, 255, 255), outline=DARK, width=6)
        d.ellipse((585, 465, 645, 525), fill=(255, 180, 90))
        d.rounded_rectangle((40, 930, 680, 1080), radius=35, fill=(90, 130, 200), outline=DARK, width=6)
    elif kind == "kitchen":
        d.rectangle((0, 1040, W, H), fill=(170, 200, 190))
        d.rounded_rectangle((520, 380, 690, 1030), radius=22, fill=(235, 245, 248), outline=DARK, width=7)
        d.line([(520, 620), (690, 620)], fill=DARK, width=5)
        d.line([(545, 470), (545, 570)], fill=DARK, width=8)
        d.line([(545, 660), (545, 780)], fill=DARK, width=8)
        for x, y, c in [(600,470,(255,90,90)),(640,520,(255,200,60)),(605,700,(90,190,120))]:
            d.ellipse((x-16,y-16,x+16,y+16), fill=c)
        d.rounded_rectangle((25, 760, 205, 1040), radius=16, fill=(255,255,255), outline=DARK, width=6)
        d.rectangle((25, 760, 205, 815), fill=(120,120,130))
        for x in (65, 130):
            d.ellipse((x-24, 845, x+24, 893), outline=DARK, width=6)
    elif kind == "bedroom":
        d.rectangle((0, 1040, W, H), fill=(120, 110, 180))
        d.rounded_rectangle((35, 400, 205, 650), radius=16, fill=(35, 45, 95), outline=(255,255,255), width=8)
        d.ellipse((120, 440, 180, 500), fill=(255, 240, 170))
        for x, y in [(70,460),(95,540),(160,580),(65,600)]:
            d.ellipse((x-6,y-6,x+6,y+6), fill=(255,255,255))
        d.rounded_rectangle((30, 960, 690, 1110), radius=30, fill=(100, 90, 190), outline=DARK, width=6)
        d.rounded_rectangle((45, 920, 230, 1010), radius=28, fill=(255,255,255), outline=DARK, width=5)
        d.polygon([(600,760),(665,760),(645,860),(620,860)], fill=(255,210,90), outline=DARK)
        d.line([(632,860),(632,1010)], fill=DARK, width=8)
    elif kind == "street":
        d.ellipse((575, 360, 675, 460), fill=(255, 215, 70), outline=(240,180,40), width=6)
        for x, hgt, c in [(20,430,(240,160,140)),(105,540,(170,200,240)),(540,500,(250,200,150)),(625,400,(190,225,190))]:
            d.rectangle((x, 900-hgt, x+85, 900), fill=c, outline=DARK, width=5)
            for wy in range(900-hgt+35, 860, 75):
                d.rectangle((x+18, wy, x+62, wy+38), fill=(255,245,190), outline=DARK, width=3)
        d.rectangle((0, 1010, W, H), fill=(80, 82, 95))
        for x in range(20, W, 130):
            d.rectangle((x, 1135, x+70, 1155), fill=(255,255,255))
    elif kind == "market":
        for x0 in (10, 500):
            for i in range(5):
                c = (235, 80, 80) if i % 2 == 0 else (255, 255, 255)
                d.polygon([(x0+i*42,390),(x0+(i+1)*42,390),(x0+(i+1)*42-12,470),(x0+i*42+12,470)], fill=c, outline=DARK)
            d.rounded_rectangle((x0+5, 930, x0+205, 1070), radius=14, fill=(170, 115, 65), outline=DARK, width=6)
            for j in range(6):
                fx, fy = x0+35+(j%3)*65, 905+(j//3)*45
                d.ellipse((fx-27,fy-27,fx+27,fy+27), fill=[(255,140,40),(235,70,70),(120,200,90)][j%3], outline=DARK, width=3)
        d.rectangle((0, 1090, W, H), fill=(215, 175, 120))
    elif kind == "cafe":
        d.rounded_rectangle((35, 410, 205, 680), radius=16, fill=(190,230,250), outline=DARK, width=7)
        d.line([(120,410),(120,680)], fill=DARK, width=5)
        for x in (90, 630):
            d.line([(x,350),(x,430)], fill=DARK, width=5)
            d.polygon([(x-42,480),(x+42,480),(x+20,425),(x-20,425)], fill=(255,190,80), outline=DARK)
        for x in (105, 615):
            d.ellipse((x-95, 960, x+95, 1015), fill=(150,95,60), outline=DARK, width=6)
            d.line([(x,1010),(x,1120)], fill=DARK, width=10)
            d.rounded_rectangle((x-28, 915, x+28, 965), radius=8, fill=(255,255,255), outline=DARK, width=4)
        d.rectangle((0, 1110, W, H), fill=(190,140,95))
    elif kind == "bus":
        d.rounded_rectangle((55, 430, 665, 1010), radius=45, fill=(255, 170, 45), outline=DARK, width=8)
        for x in (95, 230, 365, 500):
            d.rounded_rectangle((x, 490, x+105, 640), radius=16, fill=(190,230,250), outline=DARK, width=5)
        d.rectangle((55, 700, 665, 745), fill=(235, 90, 70))
        for x in (155, 565):
            d.ellipse((x-62, 950, x+62, 1074), fill=DARK)
            d.ellipse((x-28, 984, x+28, 1040), fill=(200,200,200))
        d.rectangle((0, 1060, W, H), fill=(80,82,95))

    _bg_cache[kind] = img
    return img.copy()

def draw_human(d, cx, bounce, expr, frame, talking):
    gesture = math.sin(frame / FPS * 2 * math.pi * 1.2)
    head_cy = 545 + bounce
    # legs and shoes
    d.polygon([(cx-105,900),(cx-18,900),(cx-28,1085),(cx-115,1085)], fill=PANTS, outline=DARK)
    d.polygon([(cx+18,900),(cx+105,900),(cx+115,1085),(cx+28,1085)], fill=PANTS, outline=DARK)
    d.ellipse((cx-150,1072,cx-18,1122), fill=(255,255,255), outline=DARK, width=6)
    d.ellipse((cx+18,1072,cx+150,1122), fill=(255,255,255), outline=DARK, width=6)
    d.rectangle((cx-150,1102,cx-18,1122), fill=(235,80,80))
    d.rectangle((cx+18,1102,cx+150,1122), fill=(235,80,80))
    # arms by expression
    shoulders = [(cx-128, 735+bounce), (cx+128, 735+bounce)]
    if expr == "shocked":
        hands = [(cx-235, 565+bounce), (cx+235, 565+bounce)]
    elif expr in ("happy", "laugh"):
        hands = [(cx-205, 900+bounce), (cx+225, 570+bounce+int(22*gesture))]
    elif expr in ("sad", "sleepy"):
        hands = [(cx-195, 935+bounce), (cx+195, 935+bounce)]
    elif expr == "thinking":
        hands = [(cx-205, 900+bounce), (cx+72, 665+bounce)]
    elif expr == "angry":
        hands = [(cx-105, 875+bounce), (cx+105, 875+bounce)]
    else:
        hands = [(cx-215, 815+bounce+int(28*gesture)), (cx+215, 815+bounce-int(28*gesture))]
    for (sx, sy), (hx, hy) in zip(shoulders, hands):
        if expr == "angry":
            elbow = (cx-225 if sx < cx else cx+225, 800+bounce)
            d.line([(sx,sy), elbow, (hx,hy)], fill=HOODIE, width=52, joint="curve")
        else:
            d.line([(sx,sy),(hx,hy)], fill=HOODIE, width=52)
        d.ellipse((hx-31,hy-31,hx+31,hy+31), fill=SKIN, outline=DARK, width=5)
    # torso hoodie
    d.rounded_rectangle((cx-145, 680+bounce, cx+145, 935+bounce), radius=55, fill=HOODIE, outline=DARK, width=7)
    d.line([(cx,700+bounce),(cx,850+bounce)], fill=HOODIE_DARK, width=7)
    d.polygon([(cx-82,845+bounce),(cx+82,845+bounce),(cx+58,925+bounce),(cx-58,925+bounce)],
              fill=HOODIE_DARK, outline=DARK)
    d.ellipse((cx-72,655+bounce,cx+72,725+bounce), fill=HOODIE_DARK, outline=DARK, width=5)
    # neck and ears
    d.rectangle((cx-38, head_cy+118, cx+38, head_cy+185), fill=SKIN, outline=DARK, width=4)
    d.ellipse((cx-168,head_cy-28,cx-118,head_cy+48), fill=SKIN, outline=DARK, width=5)
    d.ellipse((cx+118,head_cy-28,cx+168,head_cy+48), fill=SKIN, outline=DARK, width=5)
    # head
    d.ellipse((cx-145, head_cy-155, cx+145, head_cy+155), fill=SKIN_LIGHT, outline=DARK, width=7)
    # curly hair
    for ang in range(180, 361, 18):
        rad = math.radians(ang)
        hx = cx + int(128 * math.cos(rad))
        hy = head_cy - 42 + int(112 * math.sin(rad))
        d.ellipse((hx-43,hy-43,hx+43,hy+43), fill=HAIR)
    d.pieslice((cx-148,head_cy-178,cx+148,head_cy+28), start=180, end=360, fill=HAIR)
    for dx in (-105,-62,-18,28,72,112):
        d.ellipse((cx+dx-34,head_cy-142,cx+dx+34,head_cy-74), fill=HAIR)
    # eyebrows
    brow_y = head_cy - 42
    if expr == "angry":
        d.line([(cx-88,brow_y-16),(cx-30,brow_y+12)], fill=HAIR, width=13)
        d.line([(cx+88,brow_y-16),(cx+30,brow_y+12)], fill=HAIR, width=13)
    elif expr == "sad":
        d.line([(cx-88,brow_y+10),(cx-30,brow_y-16)], fill=HAIR, width=12)
        d.line([(cx+88,brow_y+10),(cx+30,brow_y-16)], fill=HAIR, width=12)
    elif expr == "shocked":
        d.arc((cx-92,brow_y-34,cx-28,brow_y+18), start=200, end=340, fill=HAIR, width=12)
        d.arc((cx+28,brow_y-34,cx+92,brow_y+18), start=200, end=340, fill=HAIR, width=12)
    else:
        d.line([(cx-88,brow_y),(cx-30,brow_y-6)], fill=HAIR, width=12)
        d.line([(cx+30,brow_y-6),(cx+88,brow_y)], fill=HAIR, width=12)
    # eyes
    blink = (frame % 48) < 3
    for dx in (-60, 60):
        ex, ey = cx+dx, head_cy+2
        if blink or expr in ("happy", "laugh"):
            d.arc((ex-34,ey-24,ex+34,ey+28), start=200, end=340, fill=DARK, width=10)
        elif expr == "sleepy":
            d.ellipse((ex-30,ey-18,ex+30,ey+24), fill=(255,255,255), outline=DARK, width=4)
            d.ellipse((ex-11,ey+2,ex+11,ey+22), fill=DARK)
            d.line([(ex-34,ey-12),(ex+34,ey-12)], fill=DARK, width=9)
        elif expr == "shocked":
            d.ellipse((ex-34,ey-40,ex+34,ey+40), fill=(255,255,255), outline=DARK, width=5)
            d.ellipse((ex-11,ey-11,ex+11,ey+11), fill=DARK)
        else:
            shift = 10 if expr == "thinking" else 0
            d.ellipse((ex-30,ey-34,ex+30,ey+34), fill=(255,255,255), outline=DARK, width=4)
            d.ellipse((ex-13+shift,ey-15,ex+13+shift,ey+17), fill=DARK)
            d.ellipse((ex-5+shift,ey-11,ex+5+shift,ey-1), fill=(255,255,255))
    # nose and cheeks
    d.line([(cx+4,head_cy+22),(cx-8,head_cy+58),(cx+14,head_cy+62)], fill=(150,95,60), width=7)
    d.ellipse((cx-118,head_cy+48,cx-72,head_cy+82), fill=(232,150,120))
    d.ellipse((cx+72,head_cy+48,cx+118,head_cy+82), fill=(232,150,120))
    # mouth: talks while the voice line is playing
    mouth_y = head_cy + 96
    if expr == "laugh":
        d.pieslice((cx-58,mouth_y-28,cx+58,mouth_y+72), start=0, end=180, fill=(120,45,45), outline=DARK)
        d.ellipse((cx-34,mouth_y+22,cx+34,mouth_y+52), fill=(240,120,140))
    elif expr == "shocked":
        d.ellipse((cx-27,mouth_y-24,cx+27,mouth_y+42), fill=(120,45,45), outline=DARK, width=5)
    elif expr == "sad":
        d.arc((cx-48,mouth_y+8,cx+48,mouth_y+78), start=200, end=340, fill=DARK, width=10)
    elif expr == "angry":
        d.line([(cx-42,mouth_y+18),(cx-14,mouth_y+8),(cx+14,mouth_y+20),(cx+42,mouth_y+8)], fill=DARK, width=9)
    elif talking:
        open_h = 38 if (frame // 3) % 2 == 0 else 14
        d.ellipse((cx-40,mouth_y-open_h//2,cx+40,mouth_y+open_h), fill=(120,45,45), outline=DARK, width=5)
        d.rectangle((cx-34,mouth_y-open_h//2,cx+34,mouth_y-open_h//2+13), fill=(255,255,255))
    else:
        d.arc((cx-52,mouth_y-30,cx+52,mouth_y+48), start=15, end=165, fill=DARK, width=10)

def make_frame(text, bg, expr, frame=0, total=1, scene_frame=0, scene_total=1):
    img = make_background(bg)
    d = ImageDraw.Draw(img)
    lines = textwrap.wrap(text, width=23)
    font_size = 50 if len(lines) <= 3 else 44
    line_h = 66 if len(lines) <= 3 else 58
    box_h = len(lines) * line_h + 44
    d.rounded_rectangle((42, 92, W-42, 92+box_h), radius=36, fill=(0,0,0))
    d.rounded_rectangle((32, 80, W-32, 80+box_h), radius=36, fill=(255,255,255))
    y = 80 + box_h/2 - (len(lines)-1)*line_h/2
    for line in lines:
        # Raw Arabic: Pillow/libraqm shapes it correctly. Do not reshape.
        d.text((W//2, y), line, font=get_font(font_size), fill=DARK, anchor="mm")
        y += line_h
    bounce = int(10 * math.sin(frame / FPS * 2 * math.pi * 1.1))
    talking = scene_frame < scene_total * 0.85
    draw_human(d, W//2, bounce, expr, frame, talking)
    d.rounded_rectangle((W//2-150, 1152, W//2+150, 1222), radius=35, fill=DARK)
    d.text((W//2, 1188), "MIMOUN", font=get_font(44), fill=(255,255,255), anchor="mm")
    d.rectangle((0, H-13, W, H), fill=(255,255,255))
    d.rectangle((0, H-13, int(W*(frame+1)/max(total,1)), H), fill=DARK)
    return img

def audio_duration(path, fallback_text):
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", path], text=True)
        return float(out.strip())
    except Exception:
        return len(fallback_text.split()) / 2.0 + 1.0

def send_to_discord(video, caption):
    webhook = os.environ.get("DISCORD_WEBHOOK")
    if not webhook:
        print("No DISCORD_WEBHOOK, video saved only")
        return
    with open(video, "rb") as f:
        requests.post(webhook, data={"content": caption, "username": "Mimoun Bot"},
                      files={"file": f}, timeout=180)

def make_video(story):
    scenes = story["scenes"]
    # 1) Voice first, so every scene lasts exactly as long as its line
    audios, durations = [], []
    for n, (bg, expr, line) in enumerate(scenes):
        audio = f"{OUT}/voice_{n}.mp3"
        subprocess.run(["edge-tts", "--voice", "ar-MA-JamalNeural", "--rate=-8%",
                        "--text", line, "--write-media", audio], check=False)
        if os.path.exists(audio) and os.path.getsize(audio) > 0:
            audios.append(audio)
            durations.append(max(5.5, audio_duration(audio, line) + 0.9))
        else:
            audios.append(None)
            durations.append(max(6.0, len(line.split()) / 2.0 + 1.5))
    total_seconds = sum(durations)
    if total_seconds < 125:  # always longer than 2 minutes
        extra = (125 - total_seconds) / len(durations)
        durations = [d + extra for d in durations]
        total_seconds = 125
    print("Story:", story["title"], "duration:", round(total_seconds), "seconds")
    # 2) Frames
    frames = "frames"
    os.makedirs(frames, exist_ok=True)
    total_frames = int(total_seconds * FPS)
    frame_no = 0
    for (bg, expr, line), dur in zip(scenes, durations):
        scene_frames = int(dur * FPS)
        for sf in range(scene_frames):
            make_frame(line, bg, expr, frame_no, total_frames, sf, scene_frames).save(
                f"{frames}/{frame_no:05d}.jpg", quality=82)
            frame_no += 1
    # 3) Join voice clips at the right times
    cmd = ["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{frames}/%05d.jpg"]
    real = [(a, sum(durations[:i])) for i, a in enumerate(audios) if a]
    for audio, start in real:
        cmd += ["-i", audio]
    if real:
        filters, labels = [], []
        for n, (audio, start) in enumerate(real, start=1):
            delay = int(start * 1000) + 250
            filters.append(f"[{n}:a]adelay={delay}|{delay}[a{n}]")
            labels.append(f"[a{n}]")
        filters.append("".join(labels) + f"amix=inputs={len(real)}:duration=longest,apad[a]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[a]"]
    output = f"{OUT}/mimoun.mp4"
    cmd += ["-t", str(total_seconds), "-c:v", "libx264", "-preset", "veryfast", "-crf", "27",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k",
            "-movflags", "+faststart", output]
    subprocess.run(cmd, check=True)
    # Discord free limit is 25MB: shrink if needed
    if os.path.getsize(output) > 24 * 1024 * 1024:
        small = f"{OUT}/mimoun_small.mp4"
        subprocess.run(["ffmpeg", "-y", "-i", output, "-vf", "scale=540:960",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
                        "-c:a", "aac", "-b:a", "48k", small], check=True)
        output = small
    print("Created", output, round(os.path.getsize(output)/1024/1024, 1), "MB")
    send_to_discord(output, story["caption"])

if __name__ == "__main__":
    # One long story video per run. GitHub Actions runs it 3 times/day.
    make_video(random.choice(STORIES))
