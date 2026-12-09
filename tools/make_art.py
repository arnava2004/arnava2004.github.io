"""Generate the portfolio's SVG artwork into the site's images/ folder.

Usage (from anywhere, no dependencies beyond Python 3):
    python3 tools/make_art.py

Writes images/{featured,guardfork,hindsight,homebrain,password-manager}.svg.
To update a figure, edit its function below (e.g. the measured numbers in
hindsight(), or replace the schematic curve in guardfork() with real results),
re-run, and commit the changed SVGs. The banner uses a fixed random seed, so
re-running gives the same picture unless you change the seed.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "images"
BG, PANEL, INK, DIM, LINE = "#1e252d", "#262f39", "#e6edf3", "#8a97a5", "#3a4653"
BLUE, RED, GREEN, AMBER = "#18bfef", "#ff6b6b", "#5fd38d", "#f5b44a"
FONT = "font-family=\"'Source Sans Pro',Helvetica,Arial,sans-serif\""
MONO = "font-family=\"Menlo,Consolas,monospace\""


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>')


def text(x, y, s, size=18, fill=INK, weight="normal", anchor="start", mono=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {MONO if mono else FONT}>{s}</text>')


def header(title, sub):
    return text(40, 58, title, 34, INK, "bold") + text(40, 88, sub, 17, DIM)


def box(x, y, w, h, label, sub="", stroke=LINE, fill=PANEL):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
    cy = y + h / 2 + (0 if sub else 6)
    out += text(x + w / 2, cy - (4 if sub else 0), label, 16, INK, "bold", "middle")
    if sub:
        out += text(x + w / 2, cy + 16, sub, 12.5, DIM, anchor="middle")
    return out


def arrow(x1, y1, x2, y2, color=DIM):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.8" '
            f'marker-end="url(#ah)"/>')


DEFS = (f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{DIM}"/></marker></defs>')


# GuardFork: value of the rollout state per turn, guard firings, oracle t*
def guardfork():
    W, H = 800, 500
    x0, x1, y0, y1 = 70, 760, 150, 400
    turns, tstar = 32, 17
    def val(t):  # schematic: success probability stays high, then collapses after t*
        return 0.82 - 0.03 * math.sin(t) if t < tstar else 0.08 + 0.7 * math.exp(-(t - tstar) * 0.9)
    px = lambda t: x0 + (x1 - x0) * (t - 1) / (turns - 1)
    py = lambda v: y1 - (y1 - y0) * v
    b = DEFS + header("GuardFork", "Which turn broke the rollout? Free guards vs. a Monte Carlo oracle")
    for v in (0, 0.5, 1):
        b += f'<line x1="{x0}" y1="{py(v)}" x2="{x1}" y2="{py(v)}" stroke="{LINE}" stroke-dasharray="3 5"/>'
        b += text(x0 - 10, py(v) + 5, f"{v:g}", 13, DIM, anchor="end")
    b += f'<rect x="{px(tstar)}" y="{y0}" width="{x1 - px(tstar)}" height="{y1 - y0}" fill="{RED}" opacity="0.06"/>'
    pts = " ".join(f"{px(t):.1f},{py(val(t)):.1f}" for t in range(1, turns + 1))
    b += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="3"/>'
    for t in range(1, turns + 1):
        b += f'<circle cx="{px(t):.1f}" cy="{py(val(t)):.1f}" r="4" fill="{BG}" stroke="{BLUE}" stroke-width="2"/>'
    # oracle change point
    b += f'<line x1="{px(tstar)}" y1="{y0 - 18}" x2="{px(tstar)}" y2="{y1}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>'
    b += text(px(tstar) - 8, y0 - 24, "oracle t*", 14, INK, "bold", "end")
    # guard firings on the turn axis
    for t, g in ((18, "G3"), (23, "G2"), (27, "G2")):
        b += f'<path d="M{px(t)},{y1 + 12} l7,14 h-14 z" fill="{RED}"/>'
        b += text(px(t), y1 + 44, g, 13, RED, "bold", "middle")
    b += f'<path d="M{px(tstar)},{y1 + 66} h{px(18) - px(tstar)}" stroke="{AMBER}" stroke-width="3"/>'
    b += text(px(18) + 12, y1 + 72, "first guard g lands 1 turn from t*  →  fork here", 14, AMBER)
    b += text(x0, y1 + 30, "turn →", 13, DIM)
    b += text(x0, y0 - 24, "V̂(s_t): success rate of K continuations", 13, DIM)
    b += text(W - 20, H - 12, "schematic, not a result", 11, DIM, anchor="end")
    return svg(W, H, b)


# Hindsight: the measured 5-agent fan-out, baseline vs cached
def hindsight():
    W, H = 800, 500
    b = header("Hindsight", "A build cache for coding agents: 5 agents, 5 worktrees, 1 shared daemon")
    b += text(40, 140, "EXECUTION-SECONDS", 13, DIM, "bold")
    scale = 600 / 50.1
    for i, (label, v, c) in enumerate((("baseline", 50.1, DIM), ("cached", 11.7, BLUE))):
        y = 158 + i * 52
        b += text(40, y + 25, label, 16, INK)
        b += f'<rect x="130" y="{y}" width="{v * scale:.1f}" height="36" rx="4" fill="{c}"/>'
        b += text(130 + v * scale + 10, y + 25, f"{v}s", 16, INK, "bold")
    b += text(760, 240, "−77%", 44, BLUE, "bold", "end")
    b += text(40, 300, "THE 15 SHELL COMMANDS THE AGENTS RAN (cached arm)", 13, DIM, "bold")
    kinds = ["executed"] * 7 + ["served"] * 8
    for i, k in enumerate(kinds):
        x, y = 40 + i * 48, 316
        if k == "executed":
            b += f'<rect x="{x}" y="{y}" width="38" height="38" rx="5" fill="{DIM}"/>'
        else:
            b += f'<rect x="{x + 1}" y="{y + 1}" width="36" height="36" rx="5" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
            b += f'<path d="M{x + 11},{y + 20} l6,6 l11,-13" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
    b += f'<rect x="40" y="378" width="14" height="14" rx="3" fill="{DIM}"/>' + text(62, 390, "7 executed", 14, INK)
    b += f'<rect x="170" y="378" width="14" height="14" rx="3" fill="none" stroke="{BLUE}" stroke-width="2"/>'
    b += text(192, 390, "8 replayed from cache (5 coalesced while in flight)", 14, INK)
    b += text(40, 440, "key = sha256(git tree ‖ installed-deps fingerprint ‖ cwd ‖ command)", 14, DIM, mono=True)
    b += text(W - 20, H - 12, "measured: 1 task, 1 machine; wall clock unchanged", 11, DIM, anchor="end")
    return svg(W, H, b)


# Home Brain: everything runs on one laptop
def homebrain():
    W, H = 800, 500
    b = DEFS + header("Home Brain", "A private LLM that never leaves my laptop")
    b += f'<rect x="30" y="118" width="740" height="330" rx="18" fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="8 6"/>'
    b += text(48, 142, "M4 PRO · NOTHING LEAVES THIS BOX", 12.5, GREEN, "bold")
    b += box(55, 170, 130, 70, "My exports", "notes · chats · docs")
    b += box(235, 170, 130, 70, "Ingest", "RAG corpus + SFT set")
    b += box(415, 170, 140, 70, "LanceDB", "sentence embeddings")
    b += box(605, 170, 140, 70, "FastAPI", "chat + retrieval", BLUE)
    b += box(605, 290, 140, 70, "MLX server", "Qwen2.5-3B · 4-bit", BLUE)
    b += box(415, 290, 140, 70, "LoRA", "personalization")
    b += box(235, 290, 130, 70, "Eval", "50 frozen questions")
    b += box(55, 290, 130, 70, "Dashboard", "metrics.db")
    b += arrow(185, 205, 233, 205) + arrow(365, 205, 413, 205) + arrow(555, 205, 603, 205)
    b += arrow(675, 240, 675, 288) + arrow(605, 325, 557, 325) + arrow(415, 325, 367, 325) + arrow(235, 325, 187, 325)
    b += arrow(300, 240, 300, 288)
    b += text(55, 410, "research tracks:", 14, DIM, "bold")
    b += text(170, 410, "KV-cache eviction vs. personal context  ·  small diffusion LM", 14, INK)
    return svg(W, H, b)


# Password manager: how the vault key is derived (replaces a third-party screenshot)
def password():
    W, H = 800, 500
    b = DEFS + header("Password Manager", "A Chrome extension that never stores your master password")
    b += box(40, 150, 200, 70, "Master password", "typed, never saved", AMBER)
    b += box(40, 270, 200, 70, "Device secret", "random, per user")
    b += box(300, 205, 180, 80, "Key derivation", "slow, salted hash")
    b += box(540, 205, 220, 80, "AES-256 key", "lives in memory only", BLUE)
    b += box(540, 360, 220, 80, "Encrypted vault", "all stored passwords")
    b += arrow(240, 185, 298, 230) + arrow(240, 305, 298, 262) + arrow(480, 245, 538, 245)
    b += arrow(650, 285, 650, 358)
    b += text(670, 330, "encrypt / decrypt", 13, DIM)
    # lock icon
    b += f'<rect x="120" y="390" width="60" height="46" rx="6" fill="none" stroke="{BLUE}" stroke-width="3"/>'
    b += f'<path d="M132,390 v-12 a18,18 0 0 1 36,0 v12" fill="none" stroke="{BLUE}" stroke-width="3"/>'
    b += text(200, 410, "+ strong password generator", 15, INK)
    b += text(200, 432, "built into the popup", 13, DIM)
    return svg(W, H, b)


# Wide featured banner: a branching agent trajectory tree (forks + parallel agents)
def banner():
    W, H = 1600, 640
    rnd = random.Random(7)
    b = f'<defs><radialGradient id="g" cx="0.3" cy="0.5" r="0.8"><stop offset="0" stop-color="#24303c"/><stop offset="1" stop-color="{BG}"/></radialGradient></defs>'
    b += f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
    edges, nodes, live = [], [], {}
    def grow(x, y, depth, alive, lane):
        nodes.append((x, y, alive, depth))
        if depth == 0 or x > W - 80:
            return
        if not alive:  # a dead fork fizzles out after a step or two
            depth = min(depth, rnd.choice((1, 2)))
        kids = 2 if alive and live[lane] < 3 and rnd.random() < 0.3 else 1
        if kids == 2:
            live[lane] += 1
        for k in range(kids):
            nx = x + rnd.uniform(95, 140)
            ny = y + (rnd.uniform(-110, 110) if kids == 2 else rnd.uniform(-35, 35))
            ny = max(lane - 60, min(lane + 60, ny))
            child_alive = alive and (k == 0 or rnd.random() < 0.35)
            edges.append((x, y, nx, ny, child_alive))
            grow(nx, ny, depth - 1, child_alive, lane)
    for y in (110, 250, 390, 530):
        live[y] = 1
        grow(70 + rnd.uniform(0, 60), y, 12, True, y)
    for x1, y1, x2, y2, alive in edges:
        mx = (x1 + x2) / 2
        b += (f'<path d="M{x1:.0f},{y1:.0f} C{mx:.0f},{y1:.0f} {mx:.0f},{y2:.0f} {x2:.0f},{y2:.0f}" fill="none" '
              f'stroke="{BLUE if alive else LINE}" stroke-width="{2.4 if alive else 1.4}" opacity="{0.85 if alive else 0.7}"/>')
    for x, y, alive, depth in nodes:
        r = 5 if alive else 3.5
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{BLUE if alive else BG}" stroke="{BLUE if alive else DIM}" stroke-width="1.6"/>'
    return svg(W, H, b)


for name, fn in {"guardfork": guardfork, "hindsight": hindsight, "homebrain": homebrain,
                 "password-manager": password, "featured": banner}.items():
    with open(f"{OUT}/{name}.svg", "w") as f:
        f.write(fn())
print("ok")
