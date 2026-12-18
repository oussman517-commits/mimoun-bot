import os, random, subprocess, textwrap, requests
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

W, H = 1080, 1920
OUT = "videos"
os.makedirs(OUT, exist_ok=True)

IDEAS = [
    ("أنا ملي كنقول غادي نبدا الدايت", "ولكن ماما طيبات الكسكسو", "ميمون والدايت 😹 #المغرب #ميمون #ضحك #fyp"),
    ("أنا كنتسنى الراتب", "الراتب قال ليا: أنا غادي نمشي", "الراتب ما كيصبرش 😭 #ميمون #المغرب #fyp"),
    ("ملي كنقول غير 5 دقايق ونفيق", "كنفيق من بعد ساعتين", "شكون بحالي؟ 😹 #ميمون #نوم #المغرب"),
    ("أنا والويفي ملي كيقطع", "الحياة وقفات رسميا", "الويفي هو الحياة 📶 #ميمون #ضحك"),
    ("ملي كنفتح الثلاجة", "وكنلقى غير الما والضو", "خيبة أمل 😭 #ميمون #المغرب #fyp"),
    ("أنا ملي كنشوف الثمن", "كنرجع السلعة بشوية وكنهرب", "الغلاء قتلنا 😭 #ميمون #المغرب"),
]
COLORS = [(255,209,102),(118,200,255),(255,140,170),(160,255,190),(210,180,255)]

def ar(text):
    return get_display(arabic_reshaper.reshape(text))

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_frame(text, color, scale=1.0, y_offset=0):
    img = Image.new("RGB", (W,H), color)
    draw = ImageDraw.Draw(img)
    lines = textwrap.wrap(text, width=18)
    y = 260
    for line in lines:
        draw.text((W//2, y), ar(line), font=get_font(92), fill=(20,20,20), anchor="mm")
        y += 125
    # Simple Mimoun placeholder until we add his real PNG
    r = int(320 * scale)
    cx, cy = W//2, 1080 + y_offset
    draw.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255,255,255), outline=(20,20,20), width=12)
    draw.polygon([(cx-r+60,cy-r+80),(cx-r+130,cy-r-130),(cx-80,cy-r+20)], fill=(255,255,255), outline=(20,20,20))
    draw.polygon([(cx+r-60,cy-r+80),(cx+r-130,cy-r-130),(cx+80,cy-r+20)], fill=(255,255,255), outline=(20,20,20))
    draw.ellipse((cx-150,cy-80,cx-60,cy+10), fill=(20,20,20))
    draw.ellipse((cx+60,cy-80,cx+150,cy+10), fill=(20,20,20))
    draw.arc((cx-110,cy+40,cx+110,cy+190), start=15, end=165, fill=(20,20,20), width=12)
    draw.text((W//2, 1640), "MIMOUN", font=get_font(86), fill=(20,20,20), anchor="mm")
    return img

def send_to_discord(video, caption):
    webhook = os.environ.get("DISCORD_WEBHOOK")
    if not webhook:
        print("No DISCORD_WEBHOOK, video saved only")
        return
    with open(video, "rb") as f:
        requests.post(webhook, data={"content": caption}, files={"file": f}, timeout=60)

def make_video(index, idea):
    hook, punch, caption = idea
    color = random.choice(COLORS)
    frames = f"frames_{index}"
    os.makedirs(frames, exist_ok=True)
    for i in range(180):
        text = hook if i < 90 else punch
        scale = 1 + 0.08 * ((i % 30) / 30)
        y = -18 if (i//15) % 2 else 18
        make_frame(text, color, scale, y).save(f"{frames}/{i:04d}.png")
    audio = f"{OUT}/voice_{index}.mp3"
    subprocess.run(["edge-tts","--voice","ar-MA-JamalNeural","--text",f"{hook}. {punch}","--write-media",audio], check=False)
    output = f"{OUT}/mimoun_{index}.mp4"
    cmd = ["ffmpeg","-y","-framerate","30","-i",f"{frames}/%04d.png"]
    if os.path.exists(audio):
        cmd += ["-i", audio, "-shortest"]
    cmd += ["-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",output]
    subprocess.run(cmd, check=True)
    send_to_discord(output, caption)
    print("Created", output)

if __name__ == "__main__":
    # One video per run. GitHub Actions runs it 3 times/day.
    make_video(1, random.choice(IDEAS))
