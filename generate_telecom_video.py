import math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080
FPS = 30
AUDIO_FILE = "audio.mp3"
LOGO_FILE = "logo.png"
OUT_VIDEO = "ZeraOS_Telecom_Synced.mp4"

probe = subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", AUDIO_FILE
]).decode().strip()
DURATION = float(probe)
TOTAL_FRAMES = int(math.ceil(DURATION * FPS))

raw_audio = subprocess.check_output([
    "ffmpeg", "-v", "error", "-i", AUDIO_FILE,
    "-f", "f32le", "-ac", "1", "-ar", str(FPS), "-"
])
amp = np.frombuffer(raw_audio, dtype=np.float32)
if len(amp) < TOTAL_FRAMES:
    amp = np.pad(amp, (0, TOTAL_FRAMES - len(amp)))
amp = np.abs(amp[:TOTAL_FRAMES])
amp = amp / (np.max(amp) + 1e-6)

logo = Image.open(LOGO_FILE).convert("RGBA")
clean_data = [(255, 255, 255, 0) if (r > 235 and g > 235 and b > 235) else (r, g, b, a) for r, g, b, a in logo.getdata()]
logo.putdata(clean_data)
logo = logo.crop(logo.getbbox() or (0, 0, logo.width, logo.height))
logo_small = logo.resize((120, 120), Image.Resampling.LANCZOS)
logo_large = logo.resize((260, 260), Image.Resampling.LANCZOS)

try:
    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
except:
    font_title = font_sub = ImageFont.load_default()

def draw_tower(draw, cx, cy, t, level, color=(0, 230, 255)):
    # 5G टावर स्ट्रक्चर
    draw.polygon([(cx, cy - 180), (cx - 55, cy + 160), (cx + 55, cy + 160)], outline=color, width=3)
    for y_off in [-90, -10, 70]:
        w = int((y_off + 180) * 0.16)
        draw.line([(cx - w, cy + y_off), (cx + w, cy + y_off)], fill=color, width=2)
    # टावर से निकलती लाइव रेडियो तरंगें
    for r_idx in range(1, 5):
        rad = ((t * 90 + r_idx * 55) % 240) + 20
        alpha_col = (0, max(60, 255 - int(rad)), 255)
        draw.arc([cx - rad, cy - 180 - rad, cx + rad, cy - 180 + rad], 200, 340, fill=alpha_col, width=3)
    draw.ellipse((cx - 10 - level*6, cy - 190 - level*6, cx + 10 + level*6, cy - 170 + level*6), fill=(255, 210, 0))

def draw_quantum_chip(draw, cx, cy, t, level):
    # QPU क्वांटम प्रोसेसर और Qubit ग्रिड
    draw.rounded_rectangle((cx - 220, cy - 220, cx + 220, cy + 220), radius=24, fill=(12, 24, 48), outline=(0, 230, 255), width=3)
    for gx in range(-150, 151, 75):
        for gy in range(-150, 151, 75):
            pulse = math.sin(t * 4 + gx + gy) * 6
            draw.ellipse((cx + gx - 14 - pulse, cy + gy - 14 - pulse, cx + gx + 14 + pulse, cy + gy + 14 + pulse),
                         fill=(0, 200, 255), outline=(255, 200, 0), width=2)
            if gx < 150:
                draw.line([(cx + gx, cy + gy), (cx + gx + 75, cy + gy)], fill=(40, 140, 200), width=2)
            if gy < 150:
                draw.line([(cx + gx, cy + gy), (cx + gx, cy + gy + 75)], fill=(40, 140, 200), width=2)

def draw_earth_satellites(draw, cx, cy, t, seismic=False):
    # पृथ्वी और LEO सैटेलाइट कक्षाएँ
    draw.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), fill=(10, 45, 95), outline=(0, 210, 255), width=4)
    for lat in [-100, -40, 20, 80]:
        draw.arc((cx - 165, cy + lat - 25, cx + 165, cy + lat + 25), 0, 180, fill=(20, 110, 160), width=2)
    # घूमते हुए LEO सैटेलाइट्स
    for s in range(3):
        ang = t * (1.1 + s * 0.3) + s * 2.1
        rx, ry = 310, 110 + s * 35
        sx = cx + math.cos(ang) * rx
        sy = cy + math.sin(ang) * ry
        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(30, 90, 130), width=1)
        draw.rectangle((sx - 14, sy - 8, sx + 14, sy + 8), fill=(255, 210, 0))
        # सैटेलाइट से पृथ्वी तक लेज़र/RF बीम
        draw.line([(sx, sy), (cx + math.cos(ang)*90, cy + math.sin(ang)*60)], fill=(0, 255, 170), width=2)
    if seismic:
        # भूकंप की तरंगें (Seismic Ripples)
        for w in range(3):
            sr = ((t * 80 + w * 40) % 130) + 10
            draw.ellipse((cx + 60 - sr, cy + 50 - sr, cx + 60 + sr, cy + 50 + sr), outline=(255, 70, 70), width=3)

ffmpeg_cmd = [
    "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
    "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24", "-r", str(FPS),
    "-i", "-", "-i", AUDIO_FILE,
    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
    "-shortest", OUT_VIDEO
]
proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

for f in range(TOTAL_FRAMES):
    t = f / FPS
    level = float(amp[f])
    img = Image.new("RGB", (WIDTH, HEIGHT), (5, 10, 20))
    draw = ImageDraw.Draw(img)

    # हल्का साइबर ग्रिड
    for gx in range(0, WIDTH, 100):
        draw.line([(gx, 0), (gx, HEIGHT)], fill=(12, 22, 38), width=1)
    for gy in range(0, HEIGHT, 100):
        draw.line([(0, gy), (WIDTH, gy)], fill=(12, 22, 38), width=1)

    if t < 46:
        title = "5G/6G CYBER-PHYSICAL NETWORK & Z3 SAFETY SHIELD"
        sub = "Blocking AI Hallucinations Before BGP / Tower Execution"
        draw_tower(draw, 420, 560, t, level)
        draw_tower(draw, 1480, 560, t + 1.2, level)
        # सब-सी फाइबर केबल और Z3 प्रूफ शील्ड
        draw.line([(420, 720), (960, 580), (1480, 720)], fill=(0, 255, 160), width=5)
        shield_r = 120 + int(level * 20)
        draw.ellipse((960 - shield_r, 580 - shield_r, 960 + shield_r, 580 + shield_r), outline=(0, 230, 255), width=5)
        draw.text((865, 568), "Z3 VERIFIED", font=font_sub, fill=(0, 255, 160))

    elif t < 78:
        title = "MASSIVE MIMO BEAMFORMING & REAL-TIME SPECTRUM"
        sub = "Sub-Millisecond RF Interference & Traffic Spike Control"
        draw_tower(draw, 500, 580, t, level)
        # लाइव बीमफॉर्मिंग किरणें
        for b in range(-4, 5):
            bx = 1350 + math.sin(t * 2 + b) * 140
            by = 540 + b * 55
            draw.line([(500, 400), (bx, by)], fill=(0, 220, 255) if b % 2 == 0 else (255, 200, 0), width=3)
            draw.ellipse((bx - 16, by - 16, bx + 16, by + 16), fill=(0, 255, 170))

    elif t < 128:
        title = "HYBRID QUANTUM-CLASSICAL 5G/6G SELF-HEALING"
        sub = "QAOA Quantum Solver + CEGAR Automatic Fiber Rerouting"
        draw_quantum_chip(draw, 580, 560, t, level)
        # सेल्फ-हीलिंग फाइबर लूप (टूटा लाल लिंक -> ठीक होकर हरा लिंक)
        healed = (int(t) % 6) >= 2
        draw.line([(950, 420), (1550, 420)], fill=(0, 255, 150) if healed else (255, 60, 60), width=6)
        draw.line([(950, 420), (1250, 700), (1550, 420)], fill=(0, 225, 255), width=5)
        for nx, ny in [(950, 420), (1550, 420), (1250, 700)]:
            draw.ellipse((nx - 22, ny - 22, nx + 22, ny + 22), fill=(255, 205, 0))
        status_txt = "CEGAR REPAIRED: SAT VERIFIED" if healed else "FAULT DETECTED: UNSAT CORE"
        draw.text((1040, 750), status_txt, font=font_sub, fill=(0, 255, 150) if healed else (255, 80, 80))

    elif t < 174:
        title = "SOVEREIGN DATA RESIDENCY & POST-QUANTUM CRYPTO"
        sub = "GDPR Auto-Fencing (EU-West-1) + FIPS-203 ML-KEM-1024"
        # बाएँ तरफ ब्लॉक किया गया US रूट, दाएँ तरफ सुरक्षित EU ज़ोन
        draw.rounded_rectangle((220, 380, 720, 720), radius=20, outline=(255, 70, 70), width=4)
        draw.text((310, 530), "US-CENTRAL1 [BLOCKED]", font=font_sub, fill=(255, 80, 80))
        draw.rounded_rectangle((1120, 380, 1680, 720), radius=20, outline=(0, 255, 160), width=4)
        draw.text((1200, 510), "EUROPE-WEST1 [SAT SAFE]", font=font_sub, fill=(0, 255, 160))
        draw.text((1200, 560), "ML-KEM-1024 + WORM SEAL", font=font_sub, fill=(0, 225, 255))
        draw.line([(920, 550), (1120, 550)], fill=(0, 255, 160), width=6)

    elif t < 214:
        title = "LEO SATELLITE HANDOVERS & SEISMIC DISASTER FAILOVER"
        sub = "27,000 km/h Orbital Routing + Subsea Cable Quake Recovery"
        draw_earth_satellites(draw, 620, 560, t, seismic=True)
        # कैरियर सेटलमेंट और Multi-Sig विज़ुअल
        draw.rounded_rectangle((1120, 360, 1720, 740), radius=20, fill=(10, 22, 42), outline=(255, 200, 0), width=3)
        draw.text((1170, 420), "SEISMIC FAILOVER : ACTIVE", font=font_sub, fill=(0, 255, 160))
        draw.text((1170, 490), "ORBITAL HANDOVER : 0% LOSS", font=font_sub, fill=(0, 225, 255))
        draw.text((1170, 560), "CARRIER CLEARING : DUAL-SIG OK", font=font_sub, fill=(255, 210, 0))
        draw.text((1170, 630), "AUDIT LEDGER     : ED25519 SEAL", font=font_sub, fill=(0, 255, 160))

    else:
        title = "ZERAOS // AUTONOMOUS CARRIER-GRADE FUTURE"
        sub = "Self-Healing | Quantum-Ready | Zero-Outage Telecom"
        draw_earth_satellites(draw, 960, 570, t, seismic=False)
        img.paste(logo_large, (960 - 130, 570 - 130), logo_large)

    # क्लीन टॉप हेडर और लोगो
    draw.text((80, 60), title, font=font_title, fill=(0, 235, 255))
    draw.text((80, 112), sub, font=font_sub, fill=(200, 225, 245))
    img.paste(logo_small, (WIDTH - 190, 45), logo_small)

    # नीचे लाइव ऑडियो वेवफ़ॉर्म और टाइम बार
    prog_w = int((WIDTH - 160) * (t / DURATION))
    draw.rectangle((80, HEIGHT - 50, WIDTH - 80, HEIGHT - 38), fill=(18, 32, 54))
    draw.rectangle((80, HEIGHT - 50, 80 + prog_w, HEIGHT - 38), fill=(0, 230, 255))
    draw.text((80, HEIGHT - 85), f"LIVE TELEMETRY SYNC  |  {int(t//60):02d}:{int(t%60):02d} / 03:54", font=font_sub, fill=(140, 185, 215))

    proc.stdin.write(img.tobytes())

proc.stdin.close()
proc.wait()
