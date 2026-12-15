import os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080
FPS = 30
AUDIO_FILE = "audio.mp3"
LOGO_FILE = "logo.png"
OUT_VIDEO = "ZeraOS_Telecom_Synced.mp4"

# ऑडियो की सटीक लंबाई निकालें
probe = subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", AUDIO_FILE
]).decode().strip()
DURATION = float(probe)
TOTAL_FRAMES = int(math.ceil(DURATION * FPS))

# ऑडियो एम्पलीट्यूड निकालें ताकि विज़ुअल्स आवाज़ के साथ सिंक होकर धड़कें
raw_audio = subprocess.check_output([
    "ffmpeg", "-v", "error", "-i", AUDIO_FILE,
    "-f", "f32le", "-ac", "1", "-ar", str(FPS), "-"
])
amp = np.frombuffer(raw_audio, dtype=np.float32)
if len(amp) < TOTAL_FRAMES:
    amp = np.pad(amp, (0, TOTAL_FRAMES - len(amp)))
amp = np.abs(amp[:TOTAL_FRAMES])
amp = amp / (np.max(amp) + 1e-6)

# लोगो लोड करें और ऊपरी दाएँ कोने के लिए तैयार करें
logo = Image.open(LOGO_FILE).convert("RGBA")
datas = logo.getdata()
clean_data = []
for r, g, b, a in datas:
    if r > 235 and g > 235 and b > 235:
        clean_data.append((255, 255, 255, 0))
    else:
        clean_data.append((r, g, b, a))
logo.putdata(clean_data)
logo = logo.crop(logo.getbbox() or (0, 0, logo.width, logo.height))
logo = logo.resize((130, 130), Image.Resampling.LANCZOS)

try:
    font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    font_md = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
except:
    font_lg = font_md = font_sm = ImageFont.load_default()

SCENES = [
    (0, 46, "01 // NEURO-SYMBOLIC TELECOM CONTROL PLANE",
     "Solving AI Hallucinations & NP-Hard Network Optimization",
     ["[GATE] Z3 SMT Formal Verification + CEGAR Self-Repair",
      "[CORE] Hybrid Classical-Quantum Routing Plane",
      "[GUARD] Zero BGP Loops | Zero Unverified Configs"]),
    (46, 78, "02 // REAL-TIME CYBER-PHYSICAL GUARANTEES",
     "Sub-Millisecond Pattern Recognition & Strict Safety Bounds",
     ["[AI/ML] Traffic Spikes, RF Interference & Fault Prediction",
      "[PROOF] Zero SLA Breaches | Sovereign Data Residency",
      "[SOLVE] 5G/6G Cell Routing & Spectrum Allocation"]),
    (78, 128, "03 // HYBRID QUANTUM-CLASSICAL 5G/6G ROUTING",
     "QAOA / Ising Max-Cut Solver + Z3 Pre-Execution Proof Gate",
     ["[CLASSICAL_GPU] Billing Normalization & CDR Lookups",
      "[HYBRID_QPU] Open RAN Interference & Multi-Path Fiber",
      "[CEGAR_REPAIR] UNSAT Core Pinpointed -> SAT Verified (ms)"]),
    (128, 174, "04 // ZERO-OUTAGE SOVEREIGNTY & POST-QUANTUM CRYPTO",
     "GDPR Enforcement & FIPS-203 ML-KEM-1024 Lattice Hardening",
     ["[BLOCK] EU Telemetry -> us-central1 => UNSAT REJECTED",
      "[HEAL] Auto-Rerouted to europe-west1 => SAT VERIFIED",
      "[WORM] Ed25519 + SHA-256 Immutable Merkle Audit Ledger"]),
    (174, 214, "05 // LEO SATELLITES, SEISMIC & CARRIER CLEARING",
     "27,000 km/h Orbital Handovers & Multi-Sig Financial Settlement",
     ["[NTN_LEO] Zero-Packet-Loss Satellite Handovers + CRDT Sync",
      "[SEISMIC] Live Coastal Cable Quake Failover to Satellite",
      "[TREASURY] Z3 Solvency + WebAuthn Dual-Director Quorum"]),
    (214, 999, "06 // THE FUTURE OF AUTONOMOUS TELECOM",
     "Replacing 2 AM Maintenance Windows with Mathematical Certainty",
     ["[STATUS] Self-Healing | Quantum-Ready | Zero-Outage",
      "[ENGINE] ZeraOS Neuro-Symbolic Autonomous OS",
      "[LIVE] Deterministic Carrier-Grade Execution"])
]

# नेटवर्क नोड्स
rng = np.random.default_rng(42)
nodes_x = rng.integers(120, WIDTH - 120, size=24)
nodes_y = rng.integers(240, HEIGHT - 180, size=24)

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
    img = Image.new("RGB", (WIDTH, HEIGHT), (7, 13, 24))
    draw = ImageDraw.Draw(img)

    # ग्रिड बैकग्राउंड
    for gx in range(0, WIDTH, 80):
        draw.line([(gx, 0), (gx, HEIGHT)], fill=(15, 27, 46), width=1)
    for gy in range(0, HEIGHT, 80):
        draw.line([(0, gy), (WIDTH, gy)], fill=(15, 27, 46), width=1)

    # वर्तमान सीन चुनें
    scene = SCENES[-1]
    for s in SCENES:
        if s[0] <= t < s[1]:
            scene = s
            break

    # एनिमेटेड टेलीकॉम टोपोलॉजी नोड्स और पैकेट्स
    for i in range(len(nodes_x)):
        x1 = nodes_x[i] + math.sin(t * 1.2 + i) * 14
        y1 = nodes_y[i] + math.cos(t * 1.1 + i) * 14
        for j in range(i + 1, len(nodes_x)):
            x2 = nodes_x[j] + math.sin(t * 1.2 + j) * 14
            y2 = nodes_y[j] + math.cos(t * 1.1 + j) * 14
            dist = math.hypot(x2 - x1, y2 - y1)
            if dist < 360:
                draw.line([(x1, y1), (x2, y2)], fill=(18, 65, 95), width=2)
                if (i + j) % 4 == 0:
                    prog = (t * 0.8 + i * 0.17) % 1.0
                    px = x1 + (x2 - x1) * prog
                    py = y1 + (y2 - y1) * prog
                    draw.ellipse((px-4, py-4, px+4, py+4), fill=(0, 230, 255))
        r = 7 + int(level * 6)
        draw.ellipse((x1-r, y1-r, x1+r, y1+r), fill=(0, 180, 255), outline=(255, 200, 0), width=2)

    # मुख्य HUD कार्ड
    draw.rounded_rectangle((70, 60, WIDTH - 240, 210), radius=16, fill=(11, 22, 40), outline=(0, 200, 255), width=2)
    draw.text((100, 82), scene[2], font=font_lg, fill=(0, 230, 255))
    draw.text((100, 145), scene[3], font=font_md, fill=(220, 235, 250))

    # टेलीमेट्री बॉक्सेस
    for idx, line in enumerate(scene[4]):
        by = 260 + idx * 145
        draw.rounded_rectangle((90, by, 1080, by + 115), radius=14, fill=(10, 20, 36), outline=(40, 130, 180), width=2)
        draw.text((120, by + 40), line, font=font_md, fill=(240, 248, 255))

    # दाएँ तरफ लाइव Z3 / Quantum स्टेटस पैनल
    draw.rounded_rectangle((1130, 260, WIDTH - 90, 700), radius=16, fill=(10, 20, 36), outline=(255, 195, 0), width=2)
    draw.text((1165, 290), "ZERAOS LIVE VERIFIER", font=font_md, fill=(255, 205, 0))
    draw.text((1165, 350), f"TIMESTAMP : {int(t//60):02d}:{int(t%60):02d} / 03:54", font=font_sm, fill=(180, 220, 240))
    draw.text((1165, 395), "Z3 GATE   : SAT VERIFIED", font=font_sm, fill=(0, 255, 150))
    draw.text((1165, 440), "CEGAR     : CLOSED-LOOP ACTIVE", font=font_sm, fill=(0, 230, 255))
    draw.text((1165, 485), "PQC       : ML-KEM-1024", font=font_sm, fill=(200, 180, 255))
    draw.text((1165, 530), "LEDGER    : WORM MERKLE SEALED", font=font_sm, fill=(0, 255, 150))

    # लाइव ऑडियो सिंक वेवफ़ॉर्म बार
    bars = 48
    for b in range(bars):
        idx_a = min(TOTAL_FRAMES - 1, max(0, f - bars // 2 + b))
        h = int(12 + amp[idx_a] * 95)
        bx = 1165 + b * 13
        draw.rectangle((bx, 665 - h, bx + 8, 665), fill=(0, 225, 255))

    # प्रोग्रेस बार और बॉटम स्टेटस
    prog_w = int((WIDTH - 180) * (t / DURATION))
    draw.rectangle((90, HEIGHT - 75, WIDTH - 90, HEIGHT - 55), fill=(20, 35, 58))
    draw.rectangle((90, HEIGHT - 75, 90 + prog_w, HEIGHT - 55), fill=(0, 225, 255))
    draw.text((90, HEIGHT - 115), "ZeraOS Neuro-Symbolic Autonomous OS  |  Carrier-Grade Real-Time Control Plane", font=font_sm, fill=(150, 190, 220))

    # ऊपरी दाएँ कोने में ZeraOS लोगो पेस्ट करें
    img.paste(logo, (WIDTH - 205, 65), logo)

    proc.stdin.write(img.tobytes())

proc.stdin.close()
proc.wait()
