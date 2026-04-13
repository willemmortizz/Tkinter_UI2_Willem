"""
ninja_mission_planner.py
██╗  ██╗██╗███╗   ██╗     ██████╗ ██████╗ ███████╗
██║  ██║██║████╗  ██║    ██╔═══██╗██╔══██╗██╔════╝
███████║██║██╔██╗ ██║    ██║   ██║██████╔╝███████╗
██╔══██║██║██║╚██╗██║    ██║   ██║██╔═══╝ ╚════██║
██║  ██║██║██║ ╚████║    ╚██████╔╝██║     ███████║
╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝    ╚═════╝ ╚═╝     ╚══════╝
Shadow Operations Command — Mission Intelligence System

Widgets used:
    Button, Checkbutton, Entry, Frame, Label, LabelFrame,
    Menubutton, PanedWindow, Radiobutton, Scale, Scrollbar
"""

import tkinter as tk
from tkinter import messagebox
import random
import datetime

# =============================================================
# PALETTE  — terminal green on deep black, blood-red alerts
# =============================================================
BG          = "#080c10"
PANEL       = "#0d1117"
PANEL2      = "#0a0e14"
BORDER      = "#1a2332"
GREEN       = "#00ff88"
GREEN_DIM   = "#00aa55"
GREEN_DARK  = "#003322"
RED         = "#ff2244"
AMBER       = "#ffaa00"
CYAN        = "#00ccff"
WHITE       = "#e8edf2"
MUTED       = "#4a5568"
MUTED2      = "#2d3748"

FONT_HUD    = ("Courier New", 9)
FONT_HUD_B  = ("Courier New", 9,  "bold")
FONT_MONO   = ("Courier New", 10)
FONT_MONO_B = ("Courier New", 10, "bold")
FONT_MONO_L = ("Courier New", 12, "bold")
FONT_TITLE  = ("Courier New", 13, "bold")

# =============================================================
# DATA
# =============================================================
MISSION_TYPES = [
    "Assassination", "Infiltration", "Espionage",
    "Extraction", "Sabotage", "Reconnaissance", "Escort"
]

GEAR_OPTIONS = {
    "Smoke Bombs"    : +6,
    "Shurikens"      : +4,
    "Grappling Hook" : +8,
    "Poison Darts"   : +5,
    "Katana"         : +3,
    "Flash Bombs"    : +6,
    "Disguise Kit"   : +9,
}

DIFFICULTY_MODIFIERS = {
    "Ghost"  : +20,
    "Chunin" : +5,
    "Jonin"  : -10,
    "Kage"   : -28,
}

TYPE_MODIFIERS = {
    "Reconnaissance": +15,
    "Escort"        : +10,
    "Extraction"    : +5,
    "Sabotage"      : 0,
    "Espionage"     : -5,
    "Infiltration"  : -10,
    "Assassination" : -18,
}

NINJA_RANKS = [
    (0,  19, "GENIN"),
    (20, 39, "CHUNIN"),
    (40, 59, "JONIN"),
    (60, 79, "ANBU"),
    (80, 100,"SHADOW MASTER"),
]

SAMPLE_TARGETS   = ["Lord Tanaka","The Shogun's Spy","General Kuro",
                    "The Merchant King","Shadow Broker","The Iron Daimyo"]
SAMPLE_LOCATIONS = ["Kyoto Palace","Mountain Fortress","Harbor District",
                    "Underground Bazaar","Ancient Temple","The Dark Forest"]

missions = []

# =============================================================
# PROBABILITY ENGINE
# =============================================================

def calc_probability():
    base = 65
    base -= risk_scale.get() * 0.50
    base += DIFFICULTY_MODIFIERS.get(difficulty_var.get(), 0)
    base += TYPE_MODIFIERS.get(mission_type_var.get(), 0)
    for gear, mod in GEAR_OPTIONS.items():
        if gear_vars[gear].get():
            base += mod
    if location_entry.get().strip():
        base += 3
    if target_entry.get().strip():
        base -= 4
    return max(2, min(97, round(base)))


def get_rank(prob):
    for lo, hi, rank in NINJA_RANKS:
        if lo <= prob <= hi:
            return rank
    return "UNKNOWN"


def prob_color(prob):
    if prob >= 75: return GREEN
    if prob >= 50: return CYAN
    if prob >= 30: return AMBER
    return RED


def update_probability(*_):
    """Refresh the live HUD whenever any input widget changes."""
    prob  = calc_probability()
    color = prob_color(prob)

    prob_var.set(f"{prob:02d}%")
    prob_label.config(fg=color)

    rank_var.set(get_rank(prob))
    rank_label.config(fg=color)

    filled = round(prob / 5)
    bar_var.set("[" + "█" * filled + "░" * (20 - filled) + "]")
    bar_label.config(fg=color)

    if prob >= 75:
        verdict, vc = ">> MISSION VIABLE — PROCEED", GREEN
    elif prob >= 50:
        verdict, vc = ">> MODERATE RISK — REVIEW GEAR", CYAN
    elif prob >= 30:
        verdict, vc = ">> HIGH RISK — RECONSIDER", AMBER
    else:
        verdict, vc = ">> CRITICAL — MISSION COMPROMISED", RED
    verdict_var.set(verdict)
    verdict_label.config(fg=vc)


# =============================================================
# CORE FUNCTIONS
# =============================================================

def add_mission():
    name     = mission_name_entry.get().strip()
    target   = target_entry.get().strip()
    mtype    = mission_type_var.get()
    diff     = difficulty_var.get()

    if not name:
        messagebox.showwarning("INPUT ERROR", "[ MISSION NAME REQUIRED ]"); return
    if not target:
        messagebox.showwarning("INPUT ERROR", "[ TARGET DESIGNATION REQUIRED ]"); return
    if not mtype or mtype == "[ SELECT TYPE ]":
        messagebox.showwarning("INPUT ERROR", "[ MISSION TYPE NOT SELECTED ]"); return
    if not diff:
        messagebox.showwarning("INPUT ERROR", "[ THREAT LEVEL NOT SET ]"); return

    prob = calc_probability()
    gear = [g for g, v in gear_vars.items() if v.get()]

    mission = {
        "id"        : len(missions) + 1,
        "name"      : name,
        "target"    : target,
        "location"  : location_entry.get().strip() or "UNKNOWN",
        "type"      : mtype,
        "difficulty": diff,
        "risk"      : risk_scale.get(),
        "prob"      : prob,
        "rank"      : get_rank(prob),
        "gear"      : gear,
        "status"    : "PLANNED",
        "created"   : datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    missions.append(mission)

    color = GREEN if prob >= 60 else (AMBER if prob >= 35 else RED)
    line  = f" [{mission['id']:02d}] {name[:18]:<18} | {mtype[:12]:<12} | {prob:02d}%"
    mission_listbox.insert(tk.END, line)
    mission_listbox.itemconfig(tk.END, fg=color)
    mission_listbox.see(tk.END)

    set_status(f"[ MISSION #{mission['id']:02d} LOGGED ]  {name.upper()}")
    clear_form()


def delete_mission():
    sel = mission_listbox.curselection()
    if not sel:
        messagebox.showwarning("NO TARGET", "[ SELECT A MISSION TO DELETE ]"); return
    idx = sel[0]
    name = missions[idx]["name"]
    missions.pop(idx)
    mission_listbox.delete(idx)
    clear_detail()
    set_status(f"[ MISSION PURGED ]  {name.upper()}")


def execute_mission():
    sel = mission_listbox.curselection()
    if not sel:
        messagebox.showwarning("NO TARGET", "[ SELECT A MISSION TO EXECUTE ]"); return
    idx  = sel[0]
    m    = missions[idx]
    roll = random.randint(1, 100)
    win  = roll <= m["prob"]

    m["status"] = "SUCCESS" if win else "FAILED"
    color  = GREEN if win else RED
    result = "SUCCESS" if win else "FAILED"

    old = mission_listbox.get(idx)
    mission_listbox.delete(idx)
    mission_listbox.insert(idx,
        f" [{m['id']:02d}] {m['name'][:18]:<18} | {result:<12} | {m['prob']:02d}%")
    mission_listbox.itemconfig(idx, fg=color)
    mission_listbox.selection_set(idx)

    show_detail(idx)
    set_status(f"[ EXECUTION COMPLETE ]  {m['name'].upper()}  —  {result}", color)

    msg = (f"OPERATION COMPLETE\n\nMission : {m['name']}\nTarget  : {m['target']}\n"
           f"Outcome : {'TARGET NEUTRALISED' if win else 'NINJA DID NOT RETURN'}\n"
           f"Roll    : {roll} vs {m['prob']}% threshold")
    messagebox.showinfo("MISSION REPORT", msg)


def on_select(event):
    sel = mission_listbox.curselection()
    if sel:
        show_detail(sel[0])


def show_detail(idx):
    m  = missions[idx]
    pc = prob_color(m["prob"])
    sc = GREEN if m["status"] == "SUCCESS" else (RED if m["status"] == "FAILED" else CYAN)

    detail_title_var.set(f"// {m['name'].upper()}")
    detail_vars["STATUS"].set(f"STATUS   :  {m['status']}");  detail_labels["STATUS"].config(fg=sc)
    detail_vars["TYPE"].set(f"TYPE     :  {m['type'].upper()}")
    detail_vars["DIFF"].set(f"THREAT   :  {m['difficulty'].upper()}")
    detail_vars["RISK"].set(f"RISK IDX :  {m['risk']}/100")
    detail_vars["PROB"].set(f"SUCCESS  :  {m['prob']}%");     detail_labels["PROB"].config(fg=pc)
    detail_vars["RANK"].set(f"RANK     :  {m['rank']}");      detail_labels["RANK"].config(fg=pc)
    detail_vars["TARGET"].set(f"TARGET   :  {m['target'].upper()}")
    detail_vars["LOC"].set(f"LOCATION :  {m['location'].upper()}")
    detail_vars["GEAR"].set(f"LOADOUT  :  {', '.join(m['gear']) if m['gear'] else 'NONE'}")
    detail_vars["DATE"].set(f"LOGGED   :  {m['created']}")


def clear_detail():
    detail_title_var.set("// NO MISSION SELECTED")
    for v in detail_vars.values():
        v.set("")


def clear_form():
    for e in [mission_name_entry, target_entry, location_entry]:
        e.delete(0, tk.END)
    mission_type_var.set("[ SELECT TYPE ]")
    difficulty_var.set("")
    risk_scale.set(30)
    for v in gear_vars.values():
        v.set(False)
    mission_name_entry.focus()
    update_probability()


def random_fill():
    clear_form()
    mission_name_entry.insert(0,
        f"OP-{random.choice(['SHADOW','THUNDER','SILENT','IRON','GHOST','CRIMSON'])}"
        f"-{random.choice(['WOLF','CRANE','DRAGON','SERPENT','FOX','RAVEN'])}")
    target_entry.insert(0, random.choice(SAMPLE_TARGETS))
    location_entry.insert(0, random.choice(SAMPLE_LOCATIONS))
    mission_type_var.set(random.choice(MISSION_TYPES))
    difficulty_var.set(random.choice(list(DIFFICULTY_MODIFIERS)))
    risk_scale.set(random.randint(5, 90))
    for v in gear_vars.values():
        v.set(random.choice([True, False]))
    update_probability()
    set_status("[ RANDOM INTEL LOADED ]  REVIEW AND CONFIRM")


def set_status(msg, color=None):
    status_var.set(msg)
    status_label.config(fg=color or GREEN_DIM)


# =============================================================
# WINDOW
# =============================================================

root = tk.Tk()
root.title("SHADOW OPS // MISSION INTELLIGENCE SYSTEM")
root.geometry("1060x720")
root.resizable(True, True)
root.configure(bg=BG)


def section(parent, title, **kw):
    return tk.LabelFrame(
        parent,
        text=f"  {title}  ",
        font=FONT_HUD_B,
        fg=GREEN_DIM, bg=PANEL,
        bd=1, relief="flat",
        highlightbackground=BORDER,
        highlightthickness=1,
        padx=8, pady=6,
        **kw
    )


# ── HEADER ────────────────────────────────────────────────────

header = tk.Frame(root, bg=PANEL2)
header.pack(fill="x")

tk.Label(header, text="▓▓  SHADOW OPS // MISSION INTELLIGENCE SYSTEM  ▓▓",
         font=FONT_TITLE, bg=PANEL2, fg=GREEN,
         padx=16, pady=10).pack(side="left")

clock_var = tk.StringVar()
tk.Label(header, textvariable=clock_var,
         font=FONT_HUD, bg=PANEL2, fg=MUTED, padx=16).pack(side="right")

def tick():
    clock_var.set(datetime.datetime.now().strftime("[ SYS TIME  %H:%M:%S ]"))
    root.after(1000, tick)
tick()

tk.Frame(root, bg=GREEN_DIM, height=1).pack(fill="x")

# ── MAIN PANED WINDOW ─────────────────────────────────────────

main_pane = tk.PanedWindow(root, orient="horizontal",
                           bg=BG, sashwidth=5,
                           sashrelief="flat", handlesize=0)
main_pane.pack(fill="both", expand=True, padx=6, pady=6)

left = tk.Frame(main_pane, bg=BG)
main_pane.add(left, minsize=340)

# ── SECTION 1 — Entry ─────────────────────────────────────────

frm1 = section(left, "01 // MISSION PARAMETERS")
frm1.pack(fill="x", pady=(0, 4))

entries = {}
for r, (lbl, key) in enumerate([("CODENAME :", "mission_name"),
                                  ("TARGET   :", "target"),
                                  ("LOCATION :", "location")]):
    tk.Label(frm1, text=lbl, font=FONT_HUD_B,
             bg=PANEL, fg=GREEN_DIM).grid(row=r, column=0, sticky="w", pady=2)
    e = tk.Entry(frm1, font=FONT_MONO, width=26,
                 bg=PANEL2, fg=GREEN,
                 insertbackground=GREEN,
                 relief="flat",
                 highlightthickness=1,
                 highlightbackground=BORDER,
                 highlightcolor=GREEN)
    e.grid(row=r, column=1, padx=(8, 0), pady=2, sticky="w")
    e.bind("<KeyRelease>", update_probability)
    entries[key] = e

mission_name_entry = entries["mission_name"]
target_entry       = entries["target"]
location_entry     = entries["location"]

# ── SECTION 2 — Menubutton ────────────────────────────────────

frm2 = section(left, "02 // OPERATION TYPE")
frm2.pack(fill="x", pady=(0, 4))

tk.Label(frm2, text="CATEGORY :", font=FONT_HUD_B,
         bg=PANEL, fg=GREEN_DIM).pack(side="left")

mission_type_var = tk.StringVar(value="[ SELECT TYPE ]")
mission_type_var.trace_add("write", update_probability)

menu_btn = tk.Menubutton(frm2, textvariable=mission_type_var,
                         font=FONT_MONO,
                         bg=PANEL2, fg=CYAN,
                         activebackground=BORDER, activeforeground=GREEN,
                         relief="flat",
                         highlightthickness=1, highlightbackground=BORDER,
                         padx=10, pady=4, cursor="hand2", direction="below")
menu_btn.pack(side="left", padx=(8, 0))

type_menu = tk.Menu(menu_btn, tearoff=0, font=FONT_MONO,
                    bg=PANEL2, fg=CYAN,
                    activebackground=BORDER, activeforeground=GREEN)
for mt in MISSION_TYPES:
    type_menu.add_command(label=mt, command=lambda v=mt: mission_type_var.set(v))
menu_btn.config(menu=type_menu)

# ── SECTION 3 — Radiobutton ───────────────────────────────────

frm3 = section(left, "03 // THREAT LEVEL")
frm3.pack(fill="x", pady=(0, 4))

difficulty_var = tk.StringVar(value="")
difficulty_var.trace_add("write", update_probability)

for diff, color in [("Ghost", GREEN), ("Chunin", CYAN),
                    ("Jonin", AMBER), ("Kage", RED)]:
    tk.Radiobutton(frm3, text=diff.upper(),
                   variable=difficulty_var, value=diff,
                   font=FONT_HUD_B,
                   bg=PANEL, fg=color,
                   activebackground=PANEL,
                   selectcolor=GREEN_DARK).pack(side="left", padx=8)

# ── SECTION 4 — Scale ─────────────────────────────────────────

frm4 = section(left, "04 // RISK INDEX")
frm4.pack(fill="x", pady=(0, 4))

tk.Label(frm4, text="MIN", font=FONT_HUD, bg=PANEL, fg=MUTED).pack(side="left")
risk_scale = tk.Scale(frm4, from_=0, to=100,
                      orient="horizontal", length=230,
                      bg=PANEL, fg=GREEN,
                      highlightthickness=0,
                      troughcolor=PANEL2,
                      activebackground=GREEN,
                      sliderrelief="flat",
                      tickinterval=25, resolution=5,
                      command=update_probability)
risk_scale.set(30)
risk_scale.pack(side="left", padx=4)
tk.Label(frm4, text="MAX", font=FONT_HUD, bg=PANEL, fg=RED).pack(side="left")

# ── SECTION 5 — Checkbutton ───────────────────────────────────

frm5 = section(left, "05 // LOADOUT")
frm5.pack(fill="x", pady=(0, 4))

gear_vars = {}
for i, (gear, _) in enumerate(GEAR_OPTIONS.items()):
    var = tk.BooleanVar()
    var.trace_add("write", update_probability)
    gear_vars[gear] = var
    tk.Checkbutton(frm5, text=gear, variable=var,
                   font=FONT_HUD,
                   bg=PANEL, fg=CYAN,
                   activebackground=PANEL,
                   selectcolor=GREEN_DARK,
                   cursor="hand2").grid(row=i // 2, column=i % 2,
                                        sticky="w", padx=4, pady=1)

# ── SECTION 6 — LIVE PROBABILITY HUD ─────────────────────────

frm6 = section(left, "06 // MISSION SUCCESS PROBABILITY")
frm6.pack(fill="x", pady=(0, 4))

prob_row = tk.Frame(frm6, bg=PANEL)
prob_row.pack(fill="x")

prob_var   = tk.StringVar(value="---%")
prob_label = tk.Label(prob_row, textvariable=prob_var,
                      font=("Courier New", 36, "bold"),
                      bg=PANEL, fg=MUTED)
prob_label.pack(side="left", padx=(0, 16))

side = tk.Frame(prob_row, bg=PANEL)
side.pack(side="left", fill="x", expand=True)

rank_var    = tk.StringVar(value="")
rank_label  = tk.Label(side, textvariable=rank_var,
                       font=FONT_MONO_B, bg=PANEL, fg=MUTED)
rank_label.pack(anchor="w")

bar_var     = tk.StringVar(value="[" + "░" * 20 + "]")
bar_label   = tk.Label(side, textvariable=bar_var,
                       font=FONT_HUD_B, bg=PANEL, fg=MUTED)
bar_label.pack(anchor="w", pady=2)

verdict_var   = tk.StringVar(value=">> AWAITING DATA...")
verdict_label = tk.Label(side, textvariable=verdict_var,
                         font=FONT_HUD_B, bg=PANEL, fg=MUTED)
verdict_label.pack(anchor="w")

# ── BUTTONS ───────────────────────────────────────────────────

btn_frame = tk.Frame(left, bg=BG)
btn_frame.pack(fill="x", pady=6)

for text, fg, cmd in [
    ("[ + ADD ]",   GREEN,  add_mission),
    ("[ ⚡ RNG ]",  CYAN,   random_fill),
    ("[ ✕ DEL ]",   MUTED,  delete_mission),
    ("[ ⚔ EXEC ]",  RED,    execute_mission),
    ("[ ↺ CLR ]",   MUTED2, clear_form),
]:
    tk.Button(btn_frame, text=text,
              font=FONT_HUD_B,
              bg=PANEL2, fg=fg,
              activebackground=BORDER, activeforeground=fg,
              relief="flat",
              highlightthickness=1, highlightbackground=BORDER,
              cursor="hand2", padx=8, pady=5,
              command=cmd).pack(side="left", padx=2)

# ── RIGHT PANEL ───────────────────────────────────────────────

right = tk.Frame(main_pane, bg=BG)
main_pane.add(right, minsize=380)

right_pane = tk.PanedWindow(right, orient="vertical",
                            bg=BG, sashwidth=5,
                            sashrelief="flat", handlesize=0)
right_pane.pack(fill="both", expand=True)

# ── SECTION 7 — Listbox + Scrollbar ──────────────────────────

list_outer = tk.Frame(right_pane, bg=BG)
right_pane.add(list_outer, minsize=200)

frm7 = section(list_outer, "07 // MISSION LOG")
frm7.pack(fill="both", expand=True, pady=(0, 4))

tk.Label(frm7,
         text=" [ID] CODENAME             | TYPE         | SUCCESS",
         font=FONT_HUD, bg=PANEL, fg=MUTED, anchor="w").pack(fill="x", pady=(0, 2))

scrollbar = tk.Scrollbar(frm7, orient="vertical",
                         bg=PANEL2, troughcolor=PANEL2,
                         activebackground=BORDER, relief="flat")

mission_listbox = tk.Listbox(frm7,
                             font=FONT_MONO, height=10,
                             relief="flat",
                             bg=PANEL2, fg=GREEN_DIM,
                             selectbackground=BORDER,
                             selectforeground=GREEN,
                             activestyle="none",
                             yscrollcommand=scrollbar.set,
                             highlightthickness=1,
                             highlightbackground=BORDER)
scrollbar.config(command=mission_listbox.yview)
mission_listbox.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="left", fill="y")
mission_listbox.bind("<<ListboxSelect>>", on_select)

# ── SECTION 8 — Detail panel ─────────────────────────────────

detail_outer = tk.Frame(right_pane, bg=BG)
right_pane.add(detail_outer, minsize=220)

frm8 = section(detail_outer, "08 // MISSION BRIEFING")
frm8.pack(fill="both", expand=True, pady=(4, 0))

detail_title_var = tk.StringVar(value="// NO MISSION SELECTED")
tk.Label(frm8, textvariable=detail_title_var,
         font=FONT_MONO_L, bg=PANEL, fg=GREEN, anchor="w").pack(fill="x", pady=(0, 6))
tk.Frame(frm8, bg=BORDER, height=1).pack(fill="x", pady=(0, 6))

detail_vars   = {}
detail_labels = {}

for key, color in [("STATUS", RED), ("TYPE", CYAN), ("DIFF", AMBER),
                   ("RISK", WHITE), ("PROB", GREEN), ("RANK", GREEN),
                   ("TARGET", WHITE), ("LOC", WHITE),
                   ("GEAR", MUTED), ("DATE", MUTED)]:
    var = tk.StringVar()
    lbl = tk.Label(frm8, textvariable=var, font=FONT_HUD,
                   bg=PANEL, fg=color, anchor="w")
    lbl.pack(fill="x", pady=1)
    detail_vars[key]   = var
    detail_labels[key] = lbl

clear_detail()

# ── STATUS BAR ───────────────────────────────────────────────

tk.Frame(root, bg=BORDER, height=1).pack(fill="x")
status_bar = tk.Frame(root, bg=PANEL2)
status_bar.pack(fill="x")

status_var = tk.StringVar(value="[ SYSTEM READY ]  AWAITING MISSION DATA...")
status_label = tk.Label(status_bar, textvariable=status_var,
                        font=FONT_HUD, bg=PANEL2, fg=GREEN_DIM,
                        padx=12, pady=4)
status_label.pack(side="left")
tk.Label(status_bar, text="SHADOW OPS v2.0  //  CLASSIFIED",
         font=FONT_HUD, bg=PANEL2, fg=MUTED, padx=12).pack(side="right")

# =============================================================
# INIT & LOOP
# =============================================================

update_probability()
mission_name_entry.focus()
root.mainloop()
