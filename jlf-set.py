#!/usr/bin/env python3
"""
JLF-SET — JLF Social Engineering Toolkit
Menu-driven human psychology persuasion simulator.
Delivery scope: Email and Message (SMS / IM) ONLY. No physical vectors.
Pure offline Python 3 standard library. No AI APIs required.

DEMO AND EDUCATIONAL USE ONLY.
"""

import argparse
import json
import random
import sys
from datetime import datetime
from pathlib import Path

import engine

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = Path.cwd() / "output"

class ReturnToMainMenu(Exception):
    pass


def show_header():
    print("JLF-SET - JLF Social Engineering Toolkit")
    print("Website: https://jakelo.ai/")
    print("Channels: Email and Message (SMS / IM) only. Offline mode.")


def show_startup_disclaimer():
    print("-" * 60)
    print("Ethics notice - please read before continuing:")
    print("You are responsible for your actions.")
    print("This tool is for demo and educational use only.")
    print("DO NOT USE IT TO ATTACK ANYONE. BE A GOOD HACKER AND HELP OTHERS.")
    print("DO NOT EXPLOIT THOSE WHO TRUST YOU.")
    print("-" * 60)
    try:
        ans = input("Press ENTER to acknowledge and continue (or type EXIT to quit): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print("\nExiting.")
        sys.exit(0)
    if ans in ("exit", "quit", "q", "no", "n"):
        print("Exiting JLF-SET.")
        sys.exit(0)


def prompt_input(prompt_text):
    try:
        val = input(prompt_text).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended — exiting JLF-SET cleanly.")
        raise SystemExit(0)
    if val == "99":
        raise ReturnToMainMenu()
    return val


def pause():
    prompt_input("\n[Press ENTER to continue, or 99 for Main Menu] ")


def menu_header(title):
    print("\n" + "-" * 74)
    print(f"  {title}")
    print("-" * 74)


def numbered_pick(title, items, label_key="name", extra_hint_key=None, allow_random=True, allow_auto=True):
    """
    Generic numbered menu picker.
    Returns:
      - selected item dict (with '_index' added) OR
      - "__BACK__" if user chose back OR
      - None if user wants auto/random (if allow_random)
    """
    while True:
        menu_header(title)
        for i, it in enumerate(items, 1):
            lbl = it[label_key]
            line = f"  [{i:2d}] {lbl}"
            if extra_hint_key and it.get(extra_hint_key):
                line += f"  — {it[extra_hint_key]}"
            print(line)
        extra = []
        if allow_auto:
            extra.append("  [ 0] Let JLF-SET Choose Best Match (Auto / Random)")
        if allow_random:
            extra.append("  [R] Randomize this step")
        extra.append("  [99] Return to Main Menu")
        for e in extra:
            print(e)
        print("-" * 74)
        raw = prompt_input("  jlf-set > ").upper()

        if raw in ("B", "BACK"):
            return "__BACK__"
        if raw in ("0", "", "R", "RANDOM", "AUTO"):
            return None
        if raw.isdigit():
            n = int(raw)
            if 1 <= n <= len(items):
                chosen = dict(items[n - 1])
                chosen["_index"] = n - 1
                return chosen
        print("  Invalid selection — enter a number from the list, 0 for Auto, or 99 for Main Menu.")


# ---------------------------------------------------------------------------
# Blueprint helpers
# ---------------------------------------------------------------------------

def family_scenarios(fam):
    out = []
    for i, s in enumerate(fam["scenarios"]):
        out.append({"id": s["name"], "name": s["name"], "desc": s["context"], "scenario_index": i})
    return out


def random_blueprint(data, rng=None, channel=None):
    rng = rng or random.Random()
    fam = rng.choice(data["families"])
    scen_idx = rng.randrange(len(fam["scenarios"]))
    psy = data["psych"]
    ch = channel or rng.choice(["email", "sms", "im", "sequence"])
    bp = {
        "tool": "JLF-SET",
        "version": "1.0",
        "channel": ch,
        "family_id": fam["id"],
        "scenario_index": scen_idx,
        "gap_id": rng.choice(psy["gaps"])["id"],
        "mindset_id": rng.choice(psy["mindsets"])["id"],
        "translator_id": rng.choice(psy["translators"])["id"],
        "persona_id": rng.choice(psy["personas"])["id"],
        "pressure_id": rng.choice(psy["pressure"])["id"],
        "autonomy_id": rng.choice(psy["autonomy"])["id"],
        "endpoint_id": rng.choice(psy["endpoints"])["id"],
        "seed": rng.randint(1000, 999999),
        "meta": {
            "campaign_label": f"Random Demo — {fam['title']}",
            "authorization_ref": "CLIENT-DEMO-AUTH",
            "preset_id": "",
        },
    }
    if ch == "sequence":
        bp["sequence_channel"] = rng.choice(["email", "sms", "im"])
    return bp


def describe_blueprint(data, bp):
    p = engine.get_parts(data, bp)
    ch = bp["channel"].upper()
    if ch == "SEQUENCE":
        ch = f"5-STAGE SEQUENCE ({bp.get('sequence_channel', 'email').upper()})"
    return [
        f"Channel:        {ch}",
        f"Scenario:       {p['fam']['title']} -> {p['scen']['name']}",
        f"Human Gap:      {p['gap']['name']}",
        f"Mindset:        {p['mindset']['name']} ({p['mindset']['tagline']})",
        f"Target Persona: {p['persona']['name']}",
        f"Doubt Tool:     {p['translator']['name']}",
        f"Pressure:       {p['pressure']['name']}",
        f"Autonomy Style: {p['autonomy']['name']}",
        f"CTA Endpoint:   {p['endpoint']['name']} ({p['endpoint']['metric']})",
    ]


def save_results(data, bp, salt=0):
    results = engine.generate_all(data, bp, salt=salt)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_slug = "".join(c if c.isalnum() else "_" for c in bp["family_id"])[:24]
    folder_name = f"{ts}_{safe_slug}_{salt}"
    # Ensure uniqueness
    target = OUT_DIR / folder_name
    n = 1
    while target.exists():
        target = OUT_DIR / f"{folder_name}_{n}"
        n += 1
    target.mkdir(parents=True, exist_ok=True)

    (target / "blueprint.json").write_text(json.dumps(results["blueprint"], indent=2, ensure_ascii=False), encoding="utf-8")
    (target / "demo_output.txt").write_text(results["text"], encoding="utf-8")
    (target / "psychology_report.md").write_text(results["report_md"], encoding="utf-8")
    (target / "preview.html").write_text(results["html"], encoding="utf-8")
    return target, results


def output_review_loop(data, bp, salt=0):
    """Show blueprint, generate, allow re-rolls without losing selections."""
    while True:
        menu_header("Blueprint Review — Ready to Generate Demo")
        for line in describe_blueprint(data, bp):
            print("  " + line)
        print("-" * 74)
        print("  [1] Generate Demo Now (print + save all files)")
        print("  [2] Modify one setting (change a dial)")
        print("  [99] Return to Main Menu")

        raw = prompt_input("  jlf-set > ")
        if raw == "0":
            return
        if raw == "2":
            new_bp = modify_blueprint_wizard(data, bp)
            if new_bp is not None:
                bp = new_bp
                salt = 0
            continue
        if raw in ("1", "G", "g", ""):
            run_generation_loop(data, bp, salt)
            return
        print("  Choose 1, 2, or 99.")


def run_generation_loop(data, bp, salt=0):
    while True:
        target, res = save_results(data, bp, salt=salt)
        print("\n" + "=" * 74)
        print("  DEMO GENERATED SUCCESSFULLY — FILES SAVED")
        print("=" * 74)
        for name in ("demo_output.txt", "preview.html", "psychology_report.md", "blueprint.json"):
            print(f"  {name.ljust(24)} {target / name}")
        print("=" * 74)

        print("\n" + "--- TERMINAL PREVIEW ---\n")
        txt = res["text"]
        # Keep terminal preview manageable on huge sequences
        if len(txt) > 6500:
            print(txt[:6500] + "\n\n[Preview truncated for readability — open demo_output.txt or preview.html for the full sequence.]\n")
        else:
            print(txt)

        print("-" * 74)
        print("  [1] Regenerate wording with same psychology (fresh variants)")
        print("  [2] Print full text output in terminal")
        print("  [3] Print psychology & presenter report")
        print("  [99] Return to Main Menu")
        raw = prompt_input("  jlf-set > ")
        if raw == "1":
            salt += 1
            continue
        if raw == "2":
            print("\n" + res["text"])
            continue
        if raw == "3":
            print("\n" + res["report_md"])
            continue
        if raw == "0":
            return
        print("  Choose 1, 2, 3, or 99 for Main Menu.")


def modify_blueprint_wizard(data, bp):
    bp = dict(bp)
    print("\n  Which dial do you want to change?")
    print("  [1] Scenario family & situation   [2] Human gap        [3] Core mindset")
    print("  [4] Target persona                [5] Doubt tool       [6] Pressure & autonomy")
    print("  [7] CTA endpoint                  [0] Cancel (keep unchanged)")
    c = prompt_input("  Choose dial > ")
    psy = data["psych"]
    if c == "1":
        fam = numbered_pick("Choose Scenario Family", data["families"], "title", "description")
        if fam == "__BACK__":
            return bp
        fam_obj = data["families"][fam["_index"]]
        sc_list = family_scenarios(fam_obj)
        sc = numbered_pick("Choose Specific Situation", sc_list, "name", "desc", allow_random=False)
        if sc == "__BACK__":
            return bp
        bp["family_id"] = fam_obj["id"]
        bp["scenario_index"] = 0 if sc is None else sc["scenario_index"]
    elif c == "2":
        it = numbered_pick("Choose Human Gap", psy["gaps"], "name", "essence")
        if it is None or it == "__BACK__": return bp
        bp["gap_id"] = it["id"]
    elif c == "3":
        it = numbered_pick("Choose Mindset", psy["mindsets"], "name", "tagline")
        if it is None or it == "__BACK__": return bp
        bp["mindset_id"] = it["id"]
    elif c == "4":
        it = numbered_pick("Choose Target Persona", psy["personas"], "name", "profile")
        if it is None or it == "__BACK__": return bp
        bp["persona_id"] = it["id"]
    elif c == "5":
        it = numbered_pick("Choose Doubt Translator", psy["translators"], "name", "essence")
        if it is None or it == "__BACK__": return bp
        bp["translator_id"] = it["id"]
    elif c == "6":
        pr = numbered_pick("Choose Pressure Level", psy["pressure"], "name")
        if pr is None or pr == "__BACK__": return bp
        au = numbered_pick("Choose Autonomy Style", psy["autonomy"], "name", "tagline")
        if au is None or au == "__BACK__": return bp
        bp["pressure_id"] = pr["id"]
        bp["autonomy_id"] = au["id"]
    elif c == "7":
        it = numbered_pick("Choose CTA Endpoint", psy["endpoints"], "name", "metric")
        if it is None or it == "__BACK__": return bp
        bp["endpoint_id"] = it["id"]
    return bp


def run_builder(data, channel, sequence=False):
    psy = data["psych"]

    fam = numbered_pick(
        "Step 1 — Choose Human Situation Family (16 Human Domains)",
        data["families"], label_key="title", extra_hint_key="description"
    )
    if fam == "__BACK__":
        return

    fam_obj = data["families"][fam["_index"]] if fam is not None else random.choice(data["families"])
    sc_list = family_scenarios(fam_obj)
    sc = numbered_pick(
        f"Step 2 — Specific Situation inside '{fam_obj['title']}'",
        sc_list, label_key="name", extra_hint_key="desc", allow_random=False
    )
    if sc == "__BACK__":
        return
    scen_idx = random.choice(sc_list)["scenario_index"] if sc is None else sc["scenario_index"]

    gap = numbered_pick("Step 3 — Which Human Gap / Desire to Pull? (Read -> Want)", psy["gaps"], "name", "essence")
    if gap == "__BACK__": return

    mindset = numbered_pick("Step 4 — Target Mindset at Moment of Action", psy["mindsets"], "name", "tagline")
    if mindset == "__BACK__": return

    persona = numbered_pick("Step 5 — Target Human Persona for Client Demo", psy["personas"], "name", "profile")
    if persona == "__BACK__": return

    translator = numbered_pick("Step 6 — Doubt-Handling Mechanism (How Hesitation Gets Dissolved)", psy["translators"], "name", "essence")
    if translator == "__BACK__": return

    pressure = numbered_pick("Step 7 — Time Pressure Level", psy["pressure"], "name")
    if pressure == "__BACK__": return

    autonomy = numbered_pick("Step 8 — Action Framing / Autonomy", psy["autonomy"], "name", "tagline")
    if autonomy == "__BACK__": return

    endpoint = numbered_pick("Step 9 — Simulated Demo Action Endpoint (CTA)", psy["endpoints"], "name", "metric")
    if endpoint == "__BACK__": return

    rng = random.Random()

    def pick_id(it, items):
        return it["id"] if it is not None else rng.choice(items)["id"]

    ch_final = channel
    seq_channel = None
    if sequence:
        ch_final = "sequence"
        menu_header("Sequence Channel — which delivery style should the 5 touches use?")
        print("  [1] Email sequence")
        print("  [2] SMS sequence")
        print("  [3] IM / Chat sequence")
        print("  [0] Auto")
        c = prompt_input("  jlf-set > ")
        seq_channel = {"1": "email", "2": "sms", "3": "im"}.get(c, rng.choice(["email", "sms", "im"]))

    bp = {
        "tool": "JLF-SET",
        "version": "1.0",
        "channel": ch_final,
        "family_id": fam_obj["id"],
        "scenario_index": scen_idx,
        "gap_id": pick_id(gap, psy["gaps"]),
        "mindset_id": pick_id(mindset, psy["mindsets"]),
        "translator_id": pick_id(translator, psy["translators"]),
        "persona_id": pick_id(persona, psy["personas"]),
        "pressure_id": pick_id(pressure, psy["pressure"]),
        "autonomy_id": pick_id(autonomy, psy["autonomy"]),
        "endpoint_id": pick_id(endpoint, psy["endpoints"]),
        "seed": rng.randint(1000, 999999),
        "meta": {
            "campaign_label": f"Demo — {fam_obj['scenarios'][scen_idx]['name']}",
            "authorization_ref": "CLIENT-DEMO-AUTH",
            "preset_id": "",
        },
    }
    if seq_channel:
        bp["sequence_channel"] = seq_channel
    output_review_loop(data, bp)


# ---------------------------------------------------------------------------
# Client Demo Presets menu
# ---------------------------------------------------------------------------

def run_presets(data):
    while True:
        presets = data["demos"]
        menu_header("Client Demo Presets — Built for Skeptical Clients ('I Won't Get Scammed')")
        print("  Choose a preset to load. You can generate immediately or tweak any dial first.\n")
        for i, p in enumerate(presets, 1):
            print(f"  [{i}] {p['name']}")
            print(f"       {p['tagline']}")
        print("  [99] Return to Main Menu")
        raw = prompt_input("  jlf-set > ").upper()
        if raw == "0":
            return
        if raw.isdigit() and 1 <= int(raw) <= len(presets):
            chosen = presets[int(raw) - 1]
            bp = engine.build_blueprint_for_preset(chosen, seed=random.randint(1000, 999999))
            output_review_loop(data, bp)
        else:
            print("  Invalid selection.")


# ---------------------------------------------------------------------------
# Browse scenarios & psychology reference (educational lookup)
# ---------------------------------------------------------------------------

def run_browse_scenarios(data):
    while True:
        fam = numbered_pick("Browse Human Situations — Pick a Family", data["families"], "title", "description")
        if fam == "__BACK__":
            return
        fam_obj = data["families"][fam["_index"]] if fam is not None else random.choice(data["families"])
        menu_header(f"{fam_obj['title']} — {len(fam_obj['scenarios'])} Specific Situations")
        print(fam_obj["description"] + "\n")
        for i, s in enumerate(fam_obj["scenarios"], 1):
            print(f"  [{i}] {s['name']}")
            print(f"      Hook example: {s['hooks'][0]}")
            print(f"      Subject example: {s['subjects'][0]}")
        menu_header("End of Family List")
        print("  [0] Choose another family")
        print("  [99] Return to Main Menu")
        raw = prompt_input("  jlf-set > ").upper()
        if raw in ("B", "BACK"):
            return


def run_psych_reference(data):
    psy = data["psych"]
    menu_header("Human Psychology Reference — Built into JLF-SET")
    print("\nA. Jake Lo's 5-Stage Persuasion Funnel")
    for st in psy["funnel_stages"]:
        print(f"  • {st['name']}")
        print(f"    {st['principle']}")

    print("\nB. Human Gaps (Desires & Needs)")
    for g in psy["gaps"]:
        print(f"  • {g['name']}: {g['essence']}")

    print("\nC. Seven Core Mindsets at the Moment of Action")
    for m in psy["mindsets"]:
        print(f"  • {m['name']} — {m['tagline']}")
        print(f"      Inner voice: \"{m['monologue']}\"")

    print("\nD. Four Doubt Translators (How Hesitation Dissolves)")
    for t in psy["translators"]:
        print(f"  • {t['name']}: {t['essence']}")

    print("\nE. Target Personas")
    for p in psy["personas"]:
        print(f"  • {p['name']}")
        print(f"      Strength: {p['profile']}")
        print(f"      Blind spot: {p['blind_spot']}")

    pause()


def run_load_blueprint(data):
    files = sorted(OUT_DIR.glob("*/blueprint.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        print("\nNo saved blueprints found yet. Generate one first!")
        pause()
        return
    menu_header("Load a Saved Blueprint (Most Recent 15)")
    show = files[:15]
    for i, f in enumerate(show, 1):
        rel = f.parent.name
        print(f"  [{i:2d}] {rel}")
    print("  Or paste a full path to any blueprint.json file.")
    print("  [99] Return to Main Menu")
    raw = prompt_input("  Select # or path > ")
    if raw.upper() == "0":
        return
    chosen_path = None
    if raw.isdigit() and 1 <= int(raw) <= len(show):
        chosen_path = show[int(raw) - 1]
    else:
        p = Path(raw).expanduser()
        if p.is_file():
            chosen_path = p
    if not chosen_path:
        print("  File not found.")
        pause()
        return
    try:
        bp = json.loads(chosen_path.read_text(encoding="utf-8"))
        # Validate keys exist in current data
        engine.get_parts(data, bp)
    except Exception as e:
        print(f"  Could not load blueprint: {e}")
        pause()
        return
    print("  Blueprint loaded!")
    output_review_loop(data, bp)


def run_random_menu(data):
    menu_header("Random / Surprise Me — Auto-Generate a Full Psychology Combo")
    print("  [1] Random Email demo")
    print("  [2] Random SMS demo")
    print("  [3] Random IM chat script demo")
    print("  [4] Random 5-Stage Persuasion Sequence")
    print("  [5] Pure Random (JLF-SET picks channel too)")
    print("  [99] Return to Main Menu")
    raw = prompt_input("  jlf-set > ")
    if raw == "0":
        return
    ch_map = {"1": "email", "2": "sms", "3": "im", "4": "sequence"}
    ch = ch_map.get(raw, None) if raw != "5" else None
    bp = random_blueprint(data, channel=ch)
    print("\n  Auto-generated blueprint:")
    for l in describe_blueprint(data, bp):
        print("   ", l)
    output_review_loop(data, bp)


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

def main_menu(data):
    fam_count = len(data["families"])
    scen_count = sum(len(f["scenarios"]) for f in data["families"])
    psy = data["psych"]
    while True:
        menu_header("JLF-SET Main Menu — Select Attack Surface (Demo & Education Only)")
        items = [
            "Email Scenario Builder",
            "SMS / Text Message Scenario Builder",
            "Chat / IM Script Builder (WhatsApp, Telegram, Messenger style)",
            "5-Stage Persuasion Sequence (Read → Think → Want → Time → Act)",
            "Client Demo Presets (For Skeptical 'I Won't Get Scammed' Clients)",
            "Random / Surprise Me (Auto Psychology Combo)",
            f"Browse All {fam_count} Human Situation Families ({scen_count} Scenarios)",
            f"Psychology Engine Reference ({len(psy['gaps'])} Gaps, {len(psy['mindsets'])} Mindsets, {len(psy['translators'])} Doubt Tools)",
            "Load Saved Blueprint",
            "Exit JLF-SET",
        ]
        for i, lbl in enumerate(items[:-1], 1):
            print(f"  [{i:2d}] {lbl}")
        print(f"  [ 0] {items[-1]}")
        print("-" * 74)
        raw = prompt_input("  jlf-set > ")

        try:
            if raw in ("0", "exit", "quit", "q"):
                print("\n  Stay sharp. Be a good hacker, and help others — never exploit those who trust you.")
                print("  JLF-SET exiting. You are responsible for your actions.\n")
                return
            elif raw == "1":
                run_builder(data, "email")
            elif raw == "2":
                run_builder(data, "sms")
            elif raw == "3":
                run_builder(data, "im")
            elif raw == "4":
                run_builder(data, "sequence", sequence=True)
            elif raw == "5":
                run_presets(data)
            elif raw == "6":
                run_random_menu(data)
            elif raw == "7":
                run_browse_scenarios(data)
            elif raw == "8":
                run_psych_reference(data)
            elif raw == "9":
                run_load_blueprint(data)
            else:
                print("  Invalid option — please choose a number from the menu, or 0 to exit.")
        except ReturnToMainMenu:
            print("  Returning to main menu.")
            continue


def main():
    parser = argparse.ArgumentParser(description="JLF-SET — JLF Social Engineering Toolkit (Demo & Educational Use Only)")
    parser.add_argument("--preset", type=str, default="", help="Run a demo preset directly by ID and save outputs without interactive menus")
    parser.add_argument("--seed", type=int, default=12345, help="Random seed for --preset non-interactive runs")
    parser.add_argument("--list-presets", action="store_true", help="List preset IDs and exit")
    parser.add_argument("--outdir", type=str, default="", help="Directory where demo outputs are saved (default: ./output in current working directory)")
    args = parser.parse_args()


    global OUT_DIR
    if args.outdir:
        OUT_DIR = Path(args.outdir).expanduser().resolve()
    data = engine.load_data()

    if args.list_presets:
        for p in data["demos"]:
            print(f"{p['id']:<22} {p['name']}")
        return

    if args.preset:
        match = next((p for p in data["demos"] if p["id"] == args.preset), None)
        if not match:
            print(f"Unknown preset '{args.preset}'. Use --list-presets to see valid IDs.")
            sys.exit(1)
        bp = engine.build_blueprint_for_preset(match, seed=args.seed)
        target, res = save_results(data, bp, salt=0)
        print(f"Preset '{args.preset}' generated. Saved to: {target}")
        print(res["text"])
        return

    show_header()
    show_startup_disclaimer()
    main_menu(data)


if __name__ == "__main__":
    main()
