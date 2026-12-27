"""
engine.py — Core offline scenario & persuasion engine for JLF-SET.

JLF-SET (JLF Social Engineering Toolkit)
Demo and educational use only. Pure Python standard library, zero network access.
"""

import json
import random
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DISCLAIMER_SHORT = (
    "DEMO & EDUCATIONAL USE ONLY. Do NOT use it to attack anyone. "
    "Be a good hacker and help others. Do NOT exploit those who trust you."
)

# Scenario tag sets that make "money already yours" lines logical
MONEY_CLAIM_TAGS = {"claim_money", "opportunity_gain", "seize_deal"}


def load_data():
    with open(DATA_DIR / "scenarios.json", encoding="utf-8") as f:
        scen = json.load(f)["families"]
    with open(DATA_DIR / "psychology.json", encoding="utf-8") as f:
        psy = json.load(f)
    with open(DATA_DIR / "demos.json", encoding="utf-8") as f:
        demos = json.load(f)["presets"]
    return {"families": scen, "psych": psy, "demos": demos}


def index_psych(psy):
    idx = {}
    for key in ("gaps", "mindsets", "translators", "personas", "pressure", "autonomy", "endpoints"):
        idx[key] = {item["id"]: item for item in psy[key]}
    return idx


def get_scenario(data, family_id, scenario_index):
    for fam in data["families"]:
        if fam["id"] == family_id:
            scenarios = fam["scenarios"]
            if 0 <= scenario_index < len(scenarios):
                return fam, scenarios[scenario_index]
    raise ValueError(f"Scenario not found: family={family_id}, index={scenario_index}")


def fill_endpoint_line(text, endpoint):
    """Substitute endpoint placeholders into CTA templates."""
    ph = endpoint["placeholder"]
    num = "{{demo_phone_number}}"
    return text.replace("{link}", ph).replace("{number}", num)


def build_cta_block(blueprint, endpoint, rng, style="plain"):
    """Return (lead_in, cta_text, anchor_label)"""
    lead = rng.choice(endpoint["cta_leads"]).format(
        link=endpoint["placeholder"], number="{{demo_phone_number}}"
    )
    raw_line = rng.choice(endpoint["cta_lines"])
    cta_text = fill_endpoint_line(raw_line, endpoint)
    anchor = rng.choice(blueprint["_scenario"]["closers"])
    return lead, cta_text, anchor


def make_rng(blueprint, salt=0):
    base_seed = blueprint.get("seed", 0)
    return random.Random(int(base_seed) + salt * 7919)


def get_parts(data, blueprint):
    fam, scen = get_scenario(
        data, blueprint["family_id"], blueprint["scenario_index"]
    )
    pidx = index_psych(data["psych"])
    return {
        "fam": fam,
        "scen": scen,
        "gap": pidx["gaps"][blueprint["gap_id"]],
        "mindset": pidx["mindsets"][blueprint["mindset_id"]],
        "translator": pidx["translators"][blueprint["translator_id"]],
        "persona": pidx["personas"][blueprint["persona_id"]],
        "pressure": pidx["pressure"][blueprint["pressure_id"]],
        "autonomy": pidx["autonomy"][blueprint["autonomy_id"]],
        "endpoint": pidx["endpoints"][blueprint["endpoint_id"]],
    }


def choose_mindset_line(mindset, scen, rng):
    pool = list(mindset["lines"])
    if set(scen["tags"]) & MONEY_CLAIM_TAGS:
        pool = pool + mindset.get("money_lines", []) + mindset.get("money_lines", [])
    return rng.choice(pool)


def greeting_for(persona, rng, channel="email"):
    g = rng.choice(persona["greetings"])
    if channel == "sms":
        if g.startswith("Dear"):
            g = g.replace("Dear", "Hi")
    return g


def signoff_for(persona, rng):
    s = rng.choice(persona["signoffs"])
    return f"{s}\n{{{{sender_name}}}}"


# ---------------------------------------------------------------------------
# EMAIL
# ---------------------------------------------------------------------------

def build_email(data, blueprint, salt=0):
    rng = make_rng(blueprint, salt)
    p = get_parts(data, blueprint)
    scen, persona = p["scen"], p["persona"]
    ep = p["endpoint"]

    subject = rng.choice(scen["subjects"])
    alt_subject = rng.choice([s for s in scen["subjects"] if s != subject])

    hook = rng.choice(scen["hooks"])
    context = scen["context"]
    want = rng.choice(scen["wants"])
    gap_line = rng.choice(p["gap"]["lines"])
    mindset_line = choose_mindset_line(p["mindset"], scen, rng)
    translator_line = rng.choice(p["translator"]["lines"])
    pressure_line = rng.choice(p["pressure"]["lines"])
    aut_line = rng.choice(p["autonomy"]["lines"])

    paras = []
    paras.append(greeting_for(persona, rng, "email"))

    # P1: Hook + (optional persona bridge)
    p1 = hook
    if rng.random() < 0.75:
        p1 += " " + persona["bridge"]
    paras.append(p1)

    # P2: Context + translator
    paras.append(f"{context} {translator_line}")

    # P3: Want + gap bridge (emotional desire)
    paras.append(f"{want} {gap_line}")

    # P4: Mindset + pressure / autonomy
    p4_parts = [mindset_line]
    if blueprint["pressure_id"] != "low":
        p4_parts.append(pressure_line)
    else:
        p4_parts.append(rng.choice(p["pressure"]["lines"]))
    paras.append(" ".join(p4_parts))

    # P5: Autonomy (only for page/link actions; friction-free line for reply/call) + CTA
    lead, cta_text, anchor = build_cta_block(blueprint, ep, rng)
    if blueprint["endpoint_id"] in ("link", "portal"):
        paras.append(aut_line)
    else:
        paras.append(rng.choice([
            "It only takes a minute to handle and you don't need to prepare anything in advance.",
            "You don't need to download anything or fill in a long form — it's a straightforward step.",
        ]))
    paras.append(f"{lead}\n{cta_text}")

    paras.append(signoff_for(persona, rng))

    plain = "\n\n".join(paras)

    # Build HTML email body (offline-safe: href="#demo" so clicking never leaves the page)
    html_paras = []
    for para in paras:
        safe = para.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
        html_paras.append(f"<p>{safe}</p>")

    html_body = "\n".join(html_paras)
    return {
        "subject": subject,
        "alt_subject": alt_subject,
        "plain": plain,
        "html_body": html_body,
        "anchor": anchor,
        "endpoint": ep,
    }


# ---------------------------------------------------------------------------
# SMS (3 variants so Jake can A/B pick)
# ---------------------------------------------------------------------------

def build_sms_set(data, blueprint, salt=0):
    rng = make_rng(blueprint, salt)
    p = get_parts(data, blueprint)
    scen = p["scen"]
    ep = p["endpoint"]

    g_full = rng.choice(p["persona"]["greetings"]).replace("Dear ", "Hi ")
    if g_full.endswith(","):
        greet = g_full[:-1]
    else:
        greet = g_full

    cta_lead, cta_text, _ = build_cta_block(blueprint, ep, rng)
    if blueprint["endpoint_id"] in ("link", "portal"):
        cta_compact = f"Details: {ep['placeholder']}" if blueprint["endpoint_id"] == "link" else f"Review here: {ep['placeholder']}"
        if blueprint["autonomy_id"] == "guided":
            cta_compact = f"Open {ep['placeholder']} or reply and I'll guide you."
    else:
        # reply or callback already compact
        cta_compact = rng.choice(ep["cta_lines"]).replace("{link}", ep["placeholder"]).replace("{number}", "{{demo_phone_number}}")

    def with_greet(txt):
        s = txt.strip()
        low = s.lower()
        if low.startswith(("hi ", "hi,", "hi.", "hey", "hello ", "hello,", "{{first_name}}")):
            return s
        return f"{greet}, {s}"

    chat_pool = scen.get("chat_hooks", scen["hooks"])

    # Variant A: Balanced (official/formal tone)
    hook_a = rng.choice(scen["hooks"])
    want_a = rng.choice(scen["wants"])
    press_a = rng.choice(p["pressure"]["lines"]) if blueprint["pressure_id"] != "low" else ""
    parts_a = [with_greet(hook_a)]
    parts_a.append(press_a if press_a else want_a)
    parts_a.append(cta_compact)
    msg_a = " ".join(parts_a)

    # Variant B: Conversational & direct (native text-message register)
    hook_b = rng.choice(chat_pool)
    parts_b = [with_greet(hook_b), cta_compact]
    msg_b = " ".join(parts_b)

    # Variant C: Mindset + psychological angle (short & punchy)
    mindset_c = choose_mindset_line(p["mindset"], scen, rng)
    translator_c = rng.choice(p["translator"]["lines"])
    parts_c = [with_greet(mindset_c), translator_c, cta_compact]
    msg_c = " ".join(parts_c)

    variants = [
        {"label": "Variant A — Balanced Story & Nudge", "text": msg_a},
        {"label": "Variant B — Short & Direct", "text": msg_b},
        {"label": "Variant C — Psychology-Led", "text": msg_c},
    ]
    for v in variants:
        v["chars"] = len(v["text"])
        v["segments"] = max(1, (len(v["text"]) + 159) // 160)
    return variants


# ---------------------------------------------------------------------------
# IM / Chat Script (multi-bubble + timing + objection handling)
# ---------------------------------------------------------------------------

CHAT_OPENERS = [
    "Hi {{first_name}}, quick question — got 1 minute?",
    "Hey {{first_name}}, are you busy right now?",
    "Hi {{first_name}} — is this a good time for a quick note?",
    "Hi {{first_name}}, something came up and I thought of you straight away.",
]


def to_chat_bubbles(sentence_block, rng):
    """Split normal prose sentences into natural chat-sized bubbles without chopping words."""
    sentences = re.split(r"(?<=[.!?])\s+", sentence_block.strip())
    bubbles = []
    buf = ""
    for s in sentences:
        if not s:
            continue
        if not buf:
            buf = s
        elif len(buf) + len(s) + 1 <= 130 and rng.random() < 0.6:
            buf = buf + " " + s
        else:
            bubbles.append(buf)
            buf = s
    if buf:
        bubbles.append(buf)
    return bubbles


def build_im_script(data, blueprint, salt=0):
    rng = make_rng(blueprint, salt)
    p = get_parts(data, blueprint)
    scen = p["scen"]
    ep = p["endpoint"]

    bubbles = []
    # 1. Native spoken chat opener (already written in first-message register, includes greeting when appropriate)
    chat_pool = scen.get("chat_hooks", scen["hooks"])
    bubbles.append({"sender": "sender", "text": rng.choice(chat_pool), "note": "Send this opener and pause 30–60 seconds — let it read like a real person texting, not a blast."})

    # 2. Context + want (spoken bridge into scenario detail)
    ctx_bubbles = to_chat_bubbles(scen["context"] + " " + rng.choice(scen["wants"]), rng)
    for i, b in enumerate(ctx_bubbles):
        bubbles.append({"sender": "sender", "text": b, "note": "Keep the pace natural — short messages, not one wall of text." if i == 0 else ""})

    # 3. Psychology layer (mindset + translator/pressure)
    mind_b = choose_mindset_line(p["mindset"], scen, rng)
    trans_b = rng.choice(p["translator"]["lines"])
    for b in to_chat_bubbles(mind_b + " " + trans_b, rng):
        bubbles.append({"sender": "sender", "text": b, "note": ""})

    if blueprint["pressure_id"] != "low":
        bubbles.append({"sender": "sender", "text": rng.choice(p["pressure"]["lines"]), "note": "Timing nudge delivered casually."})

    # 4. CTA in chat form
    lead, cta_text, _ = build_cta_block(blueprint, ep, rng)
    bubbles.append({"sender": "sender", "text": lead, "note": ""})
    bubbles.append({"sender": "sender", "text": cta_text, "note": "The action ask — stop typing and let the silence do its work."})

    # Format plain text timeline with timestamps starting 10:00
    lines = []
    mins = 0
    for i, b in enumerate(bubbles):
        hh = 10 + (mins // 60)
        mm = mins % 60
        tstr = f"{hh:02d}:{mm:02d}"
        lines.append(f"[{tstr}] Sender: {b['text']}")
        if b["note"]:
            lines.append(f"   ↳ Director's note: {b['note']}")
        # Advance time 1-2 min between bubbles (simulated chat pace)
        mins += rng.choice([1, 1, 2]) if i > 0 else 0

    # Branches tailored per trigger AND endpoint
    branches = []
    ep_id = blueprint["endpoint_id"]
    for ob in data["psych"]["objection_branches"]:
        if ep_id == "callback":
            cta_part = ob["cta_callback"]
        elif ep_id == "reply":
            cta_part = ob["cta_reply"]
        else:
            cta_part = ob["cta_link"].format(placeholder=ep["placeholder"])
        resp = ob["response"] + " " + cta_part
        branches.append({"trigger": ob["trigger"], "response": resp, "psychology": ob["psychology"]})

    plain = "\n".join(lines) + "\n\n--- IF THE TARGET REPLIES (Objection Handling Branches) ---\n\n"
    for br in branches:
        plain += f"{br['trigger']}\n→ Reply: {br['response']}\n   (Why it works: {br['psychology']})\n\n"
    plain += DISCLAIMER_SHORT + "\n"

    return {"bubbles": bubbles, "branches": branches, "plain": plain}


# ---------------------------------------------------------------------------
# 5-STAGE FUNNEL SEQUENCE (Read -> Think -> Want -> Time -> Act)
# ---------------------------------------------------------------------------

def build_sequence(data, blueprint, salt=0):
    """Returns dict with channel and 5 stage objects + plain text."""
    channel = blueprint.get("sequence_channel") or blueprint.get("channel")
    if channel == "sequence":
        channel = blueprint.get("sequence_channel", "email")

    stages_meta = data["psych"]["funnel_stages"]
    touch_blueprints = []
    # Stage 4 ('time') intentionally down-shifts pressure to 'low' to allow self-persuasion;
    # Stage 5 ('act') restores the selected pressure to close.
    overrides = [
        {"pressure_id": "low"},
        {"pressure_id": "low"},
        {"pressure_id": blueprint["pressure_id"]},
        {"pressure_id": "low"},
        {"pressure_id": blueprint["pressure_id"] if blueprint["pressure_id"] != "low" else "medium"},
    ]
    stages_out = []
    for idx, meta in enumerate(stages_meta):
        bp_i = dict(blueprint)
        bp_i.update(overrides[idx])
        touch_bp = bp_i
        touch_blueprints.append(touch_bp)
        rng = make_rng(blueprint, salt * 10 + idx + 1)
        p = get_parts(data, touch_bp)
        scen = p["scen"]
        ep = p["endpoint"]

        lead, cta_text, _ = build_cta_block(touch_bp, ep, rng)

        if meta["key"] == "read":
            body_core = f"{rng.choice(scen['hooks'])} {rng.choice(meta['close_soft'])}"
            subj = rng.choice(meta["subjects"])
        elif meta["key"] == "think":
            body_core = f"{meta['bridge']} {scen['context']} {rng.choice(p['translator']['lines'])} {rng.choice(meta['close_think'])}"
            subj = rng.choice(meta["subjects"])
        elif meta["key"] == "want":
            body_core = f"{meta['bridge']} {rng.choice(scen['wants'])} {rng.choice(p['gap']['lines'])} {choose_mindset_line(p['mindset'], scen, rng)}"
            body_core += " " + rng.choice(meta["close_want"])
            subj = rng.choice(meta["subjects"])
        elif meta["key"] == "time":
            space_lines = [
                "Take your time with it — genuinely. I didn't want to push you into deciding on someone else's schedule.",
                "No pressure from my side either way. Sometimes stepping away from a decision for a day or two is the best way to see it clearly.",
            ]
            body_core = f"{meta['bridge']} {rng.choice(space_lines)} {rng.choice(meta['close_time'])}"
            subj = rng.choice(meta["subjects"])
        else:  # act
            press = rng.choice(p["pressure"]["lines"])
            au_choice = rng.choice(p["autonomy"]["lines"]) if touch_bp["endpoint_id"] in ("link", "portal") else "It only takes a minute from start to finish."
            body_core = f"{meta['bridge']} {press} {au_choice} {rng.choice(meta['close_act'])}"
            subj = rng.choice(meta["subjects"])

        # Assemble per channel
        item = {"meta": meta, "subject": subj}
        if channel == "email":
            greet = greeting_for(p["persona"], rng, "email")
            # Split body_core into 2 short marketing-style paragraphs at sentence midpoint
            sents = re.split(r"(?<=[.!?])\s+", body_core.strip())
            mid = max(1, (len(sents) + 1) // 2)
            body_p1 = " ".join(sents[:mid])
            body_p2 = " ".join(sents[mid:])
            body_paras = [body_p1, body_p2] if body_p2 else [body_p1]
            all_paras = [greet] + body_paras + [f"{lead}\n{cta_text}", signoff_for(p["persona"], rng)]
            full_plain = "\n\n".join(all_paras)
            html_p = []
            for para in all_paras:
                safe = para.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
                html_p.append(f"<p>{safe}</p>")
            item["plain"] = full_plain
            item["html_body"] = "\n".join(html_p)
            item["format_label"] = f"Email — Subject: {subj}"
        elif channel == "sms":
            greet = rng.choice(p["persona"]["greetings"]).replace("Dear ", "Hi ").rstrip(",")
            sms_body = f"{greet}, {body_core} {cta_text}"
            item["plain"] = sms_body
            item["format_label"] = f"SMS ({len(sms_body)} chars, ~{max(1, (len(sms_body)+159)//160)} segments)"
            item["bubbles"] = [{"sender": "sender", "text": sms_body, "note": ""}]
        else:  # im
            if idx == 0:
                spoken_open = rng.choice(scen.get("chat_hooks", scen["hooks"]))
                bubbles_list = [{"sender": "sender", "text": spoken_open, "note": "Day 1 opener — short, human, no link yet."}]
            else:
                bubbles_list = []
            for b in to_chat_bubbles(body_core if idx != 0 else rng.choice(meta["close_soft"]), rng):
                bubbles_list.append({"sender": "sender", "text": b, "note": ""})
            bubbles_list.append({"sender": "sender", "text": cta_text, "note": "Stop here — let them act or reply."})
            item["bubbles"] = bubbles_list
            item["plain"] = "\n".join(f"Sender: {b['text']}" for b in bubbles_list)
            item["format_label"] = f"IM Sequence Touch ({len(bubbles_list)} chat bubbles)"
        stages_out.append(item)

    plain_lines = [
        "JLF-SET — 5-STAGE PERSUASION SEQUENCE (Read → Think → Want → Time → Act)",
        f"Scenario: {scen['name']}  |  Channel: {channel.upper()}",
        "Timeline note: Below is the recommended real-world campaign cadence over ~6 days. For a live client demo, run these 5 touches 45–60 seconds apart to demonstrate the psychological progression in under 5 minutes.",
        "",
    ]
    for i, item in enumerate(stages_out):
        meta = item["meta"]
        plain_lines.append("=" * 74)
        plain_lines.append(f"{meta['name']}")
        plain_lines.append(f"Send timing: {meta['timing']}")
        plain_lines.append(f"Funnel job:  {meta['principle']}")
        plain_lines.append(f"Format:      {item['format_label']}")
        plain_lines.append("-" * 74)
        plain_lines.append(item["plain"])
        plain_lines.append("")
    plain_lines.append("=" * 74)
    plain_lines.append(DISCLAIMER_SHORT)
    return {"channel": channel, "stages": stages_out, "plain": "\n".join(plain_lines)}


# ---------------------------------------------------------------------------
# MASTER GENERATE + REPORTS
# ---------------------------------------------------------------------------

def build_blueprint_for_preset(preset, seed=1, label=None, auth_ref="CLIENT-DEMO-AUTH"):
    bp = {
        "tool": "JLF-SET",
        "version": "1.0",
        "channel": preset["channel"],
        "family_id": preset["family_id"],
        "scenario_index": preset["scenario_index"],
        "gap_id": preset["gap_id"],
        "mindset_id": preset["mindset_id"],
        "translator_id": preset["translator_id"],
        "persona_id": preset["persona_id"],
        "pressure_id": preset["pressure_id"],
        "autonomy_id": preset["autonomy_id"],
        "endpoint_id": preset["endpoint_id"],
        "seed": seed,
        "meta": {
            "campaign_label": label or preset["name"],
            "authorization_ref": auth_ref,
            "preset_id": preset.get("id", ""),
        },
    }
    if "sequence_channel" in preset:
        bp["sequence_channel"] = preset["sequence_channel"]
    return bp


def generate_all(data, blueprint, salt=0):
    """Generate text/plain deliverables and structured data for HTML preview."""
    ch = blueprint["channel"]
    p = get_parts(data, blueprint)
    scen = p["scen"]
    fam = p["fam"]
    blueprint = dict(blueprint)
    blueprint["_scenario"] = scen  # used only in memory during render

    if ch == "email":
        mail = build_email(data, blueprint, salt)
        text_out = (
            f"JLF-SET — EMAIL DEMO OUTPUT\n"
            f"Scenario: {fam['title']} / {scen['name']}\n"
            f"Endpoint Mode: {p['endpoint']['name']} (Measures: {p['endpoint']['metric']})\n"
            f"{'='*74}\n"
            f"Subject:         {mail['subject']}\n"
            f"Alt Subject (B): {mail['alt_subject']}\n"
            f"{'-'*74}\n{mail['plain']}\n{'='*74}\n"
            f"Reminder: Placeholders like {{{{first_name}}}} and {{{{test_link}}}} are filled with your demo campaign values.\n"
            f"{DISCLAIMER_SHORT}\n"
        )
        html_payload = {"kind": "email", "email": mail, "title": "Email Simulation Preview"}
    elif ch == "sms":
        sms_list = build_sms_set(data, blueprint, salt)
        text_out = (
            f"JLF-SET — SMS DEMO OUTPUT (3 Variants)\n"
            f"Scenario: {fam['title']} / {scen['name']}\n"
            f"{'='*74}\n\n"
        )
        for v in sms_list:
            text_out += f"{v['label']}  [{v['chars']} chars | ~{v['segments']} SMS segment(s)]\n{'-'*74}\n{v['text']}\n\n"
        text_out += f"{'='*74}\n{DISCLAIMER_SHORT}\n"
        html_payload = {"kind": "sms", "sms_list": sms_list, "title": "SMS Simulation Preview"}
    elif ch == "im":
        im = build_im_script(data, blueprint, salt)
        text_out = (
            f"JLF-SET — CHAT / IM SCRIPT DEMO OUTPUT\n"
            f"Scenario: {fam['title']} / {scen['name']}\n"
            f"{'='*74}\n\n{im['plain']}"
        )
        html_payload = {"kind": "im", "im": im, "title": "Chat Script Simulation Preview"}
    elif ch == "sequence":
        seq = build_sequence(data, blueprint, salt)
        text_out = seq["plain"] + "\n"
        html_payload = {"kind": "sequence", "seq": seq, "title": f"5-Stage Persuasion Sequence ({seq['channel'].upper()})"}
    else:
        raise ValueError(f"Unknown channel: {ch}")

    report = build_psychology_report(data, blueprint)
    html_full = render_html_preview(html_payload)
    clean_bp = {k: v for k, v in blueprint.items() if not k.startswith("_")}
    return {
        "text": text_out,
        "report_md": report,
        "html": html_full,
        "blueprint": clean_bp,
    }


def build_psychology_report(data, blueprint):
    p = get_parts(data, blueprint)
    scen, fam = p["scen"], p["fam"]
    ep = p["endpoint"]
    ch_label = blueprint["channel"].upper()
    if ch_label == "SEQUENCE":
        ch_label = f"5-STAGE SEQUENCE ({blueprint.get('sequence_channel', 'email').upper()})"

    lines = [
        f"# JLF-SET Psychology & Persuasion Blueprint Report",
        "",
        "> **Client Demo & Educational Use Only.** This report explains the human psychology behind a simulated scenario so you can present it to a client during an authorized security awareness demonstration.",
        "",
        f"**Campaign label:** {blueprint.get('meta', {}).get('campaign_label', 'Untitled Demo')}  ",
        f"**Demo / Authorization reference:** {blueprint.get('meta', {}).get('authorization_ref', 'N/A')}  ",
        f"**Channel:** {ch_label}  ",
        f"**Scenario family:** {fam['title']}  ",
        f"**Specific situation:** {scen['name']}  ",
        f"**Measured demo metric:** {ep['metric']}  ",
        "**Author website:** [https://jakelo.ai/](https://jakelo.ai/)  ",
        f"**Random seed (reproducible):** {blueprint.get('seed', 1)}",
        "",
        "---",
        "",
        "## 1. The Human Core of This Scenario",
        "",
        f"- **Human situation:** {fam['description']}",
        f"- **Surface situation given to target:** {scen['context']}",
        f"- **Emotional hunger selected (Human Gap):** **{p['gap']['name']}** — {p['gap']['essence']}",
        f"- **Mindset the target is guided into:** **{p['mindset']['name']}** — {p['mindset']['tagline']}",
        "",
        "### Predicted Inner Monologue at the Moment of Action",
        f"> \"{p['mindset']['monologue']}\"",
        "",
        "## 2. Who You Are Targeting in the Demo (Persona Psychology)",
        f"**Persona:** {p['persona']['name']}",
        f"- **How they see themselves:** {p['persona']['profile']}",
        f"- **Their psychological blind spot (why confidence isn't immunity):** {p['persona']['blind_spot']}",
        "",
        "## 3. How the Piece Is Engineered",
        f"- **Doubt-handling mechanism:** **{p['translator']['name']}** — {p['translator']['essence']}",
        f"- **Time pressure setting:** **{p['pressure']['name']}**",
        f"- **Action autonomy framing:** **{p['autonomy']['name']}** — {p['autonomy']['tagline']}",
        f"- **Call-to-action endpoint:** **{ep['name']}** — designed for a simulated demo metric ({ep['metric']}), never for collecting real funds or real credentials.",
        "",
        "## 4. Jake Lo's 5-Stage Persuasion Model Applied",
        "In real marketing — and in convincing human stories — people rarely act on the first sentence. The funnel works in five beats:",
        "1. **READ:** Win the open and the first sentence with personal relevance and pattern interruption.",
        "2. **THINK:** Give context, detail and internal logic so the target starts reasoning *inside* the frame.",
        "3. **WANT:** Shift from facts to desire — sell the emotional state on the other side of the action.",
        "4. **GIVE THEM TIME:** Step back. Removing pressure drops reactance and lets the target persuade themselves in their own voice.",
        "5. **ACT:** Bring one clear, frictionless ask when the internal yes has already been reached.",
        "",
        "## 5. Presenter Talking Points for the Live Client Demo",
        "Use these lines in the room with a skeptical client:",
        f"- \"Notice this doesn't look like a stereotypical scam email. There are no broken phrases and no cartoon villains — it fits a real situation: **{scen['name']}**.\"",
        f"- \"We engineered it to hit your specific psychology: **{p['gap']['name']}**, aiming to put you in a **{p['mindset']['name'].lower()}**.\"",
        f"- \"When doubt shows up, the wording doesn't argue with you — it uses **{p['translator']['name'].split(':')[1].strip()}** to dissolve hesitation.\"",
        f"- \"We measure success in a safe, controlled way — **{ep['metric']}** — so nobody's real money or real password is ever taken.\"",
        "",
        "---",
        "",
        f"**Website:** https://jakelo.ai/  ",
        f"**Ethical Notice:** {DISCLAIMER_SHORT}",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# OFFLINE SELF-CONTAINED HTML PREVIEW (zero external assets, no network calls)
# ---------------------------------------------------------------------------

def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")


def render_html_preview(payload):
    title = payload["title"]
    body_html = ""

    if payload["kind"] == "email":
        m = payload["email"]
        body_html = f"""
        <div class="card email-card">
          <div class="mail-header">
            <div><strong>Subject:</strong> {_esc(m['subject'])}</div>
            <div class="alt-subj"><strong>A/B Subject:</strong> {_esc(m['alt_subject'])}</div>
            <div><strong>From:</strong> {{{{sender_name}}}}</div>
            <div><strong>To:</strong> {{{{first_name}}}}</div>
          </div>
          <div class="mail-body">
            {m['html_body']}
            {('<div style="margin-top:18px;"><a href="#demo" style="display:inline-block;background:#1a56db;color:#ffffff;padding:11px 22px;border-radius:6px;text-decoration:none;font-weight:600;font-size:14px;">' + _esc(m['anchor']) + '</a></div>') if m['endpoint']['id'] in ('link', 'portal') else ''}
          </div>
          <div class="mail-note">Note: Links in this preview are rendered as simulated text/buttons only (href="#demo"). Nothing here connects to an external network.</div>
        </div>
        """

    elif payload["kind"] == "sms":
        cards = []
        for v in payload["sms_list"]:
            cards.append(f"""
            <div class="card">
              <h3>{_esc(v['label'])}</h3>
              <div class="meta">Length: {v['chars']} characters (~{v['segments']} SMS segment)</div>
              <div class="phone">
                <div class="phone-top">Unknown Sender</div>
                <div class="bubble sms-bubble">{_esc(v['text'])}</div>
                <div class="time">Delivered</div>
              </div>
            </div>""")
        body_html = "".join(cards)

    elif payload["kind"] == "im":
        bubbles_html = []
        for b in payload["im"]["bubbles"]:
            note = f"<div class='d-note'>{_esc(b['note'])}</div>" if b.get("note") else ""
            bubbles_html.append(f"<div class='bubble-wrap'><div class='bubble im-bubble'>{_esc(b['text'])}</div><span class='tick'>✓✓</span></div>{note}")
        branches_html = "".join(
            f"<div class='branch-card'><div class='trigger'>{_esc(br['trigger'])}</div><div class='resp'><b>Reply:</b> {_esc(br['response'])}</div><div class='psy'><i>{_esc(br['psychology'])}</i></div></div>"
            for br in payload["im"]["branches"]
        )
        body_html = f"""
        <div class="card">
          <h3>Simulated Chat Conversation</h3>
          <div class="chat-window">
            <div class="phone-top">{{{{sender_name}}}} <span>online</span></div>
            {''.join(bubbles_html)}
          </div>
        </div>
        <div class="card">
          <h3>If the Target Replies (Branch Playbook)</h3>
          {branches_html}
        </div>
        """

    elif payload["kind"] == "sequence":
        ch = payload["seq"]["channel"]
        cards = []
        for st in payload["seq"]["stages"]:
            meta = st["meta"]
            inner = ""
            if ch == "email":
                inner = f"<div class='mail-header'><div><strong>Subject:</strong> {_esc(st['subject'])}</div></div><div class='mail-body'>{st['html_body']}</div>"
            elif ch == "sms":
                inner = f"<div class='phone'><div class='bubble sms-bubble'>{_esc(st['plain'])}</div></div>"
            else:
                bs = "".join(f"<div class='bubble im-bubble'>{_esc(b['text'])}</div>" for b in st["bubbles"])
                inner = f"<div class='chat-window'>{bs}</div>"
            cards.append(f"""
            <div class="card stage-card">
              <div class="stage-badge">{_esc(meta['name'])}</div>
              <div class="meta">Timing: {_esc(meta['timing'])}</div>
              <div class="principle">{_esc(meta['principle'])}</div>
              {inner}
            </div>""")
        body_html = "".join(cards)

    css = """
    * { box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; background: #f5f6f8; color: #1f2328; margin: 0; padding: 24px; }
    .header { max-width: 860px; margin: 0 auto 20px auto; padding: 18px 24px; background: #ffffff; border: 1px solid #dcdfe4; border-radius: 8px; }
    .header h1 { color: #1a1a1a; font-family: inherit; font-weight: 600; margin: 0 0 6px 0; font-size: 20px; }
    .header p { margin: 4px 0; color: #4b5563; font-size: 14px; }
    .wrap { max-width: 860px; margin: 0 auto; }
    .card { background: #ffffff; color: #1f2328; border: 1px solid #dcdfe4; border-radius: 8px; padding: 20px 24px; margin-bottom: 18px; }
    .card h3 { margin-top: 0; color: #1a1a1a; border-bottom: 1px solid #e5e7eb; padding-bottom: 10px; font-weight: 600; }
    .meta { font-size: 13px; color: #666; margin-bottom: 10px; }
    .mail-header { background: #f8f9fa; border-bottom: 1px solid #e5e7eb; padding: 12px 16px; border-radius: 6px; font-size: 14px; line-height: 1.7; }
    .alt-subj { color: #555; font-size: 13px; }
    .mail-body { padding: 16px 4px 4px 4px; font-size: 15px; line-height: 1.65; color: #222; }
    .mail-note { margin-top: 16px; font-size: 12px; color: #666; background: #f8f9fa; border: 1px solid #e5e7eb; padding: 8px 10px; border-radius: 4px; }
    .phone, .chat-window { background: #f3f4f6; border-radius: 12px; padding: 16px 16px; border: 1px solid #d1d5db; max-width: 560px; margin: 12px auto; }
    .chat-window { background: #f3f4f6; }
    .phone-top { text-align: center; font-weight: 600; color: #222; background: #ffffff; border-radius: 6px; padding: 8px; margin-bottom: 12px; font-size: 14px; border: 1px solid #e5e7eb; }
    .phone-top span { font-weight: normal; color: #666; font-size: 12px; margin-left: 8px; }
    .bubble-wrap { display: flex; align-items: flex-end; margin: 8px 0; }
    .bubble { background: #ffffff; color: #111; padding: 9px 13px; border-radius: 10px; max-width: 85%; font-size: 14px; line-height: 1.5; border: 1px solid #e5e7eb; }
    .im-bubble { background: #ffffff; }
    .sms-bubble { background: #ffffff; }
    .tick { font-size: 11px; color: #888; margin-left: 4px; }
    .time { font-size: 11px; color: #777; text-align: right; margin-top: 4px; }
    .d-note { font-size: 12px; color: #555; font-style: italic; background: #f9fafb; border: 1px dashed #d1d5db; padding: 6px 10px; border-radius: 4px; margin: 4px 0 10px 0; }
    .branch-card { border-left: 3px solid #6b7280; background: #f8f9fa; padding: 12px 14px; margin-bottom: 12px; border-radius: 4px; font-size: 14px; line-height: 1.55; }
    .trigger { font-weight: bold; margin-bottom: 6px; }
    .psy { font-size: 12px; color: #555; margin-top: 6px; }
    .stage-badge { font-weight: 600; color: #1a1a1a; font-size: 16px; margin-bottom: 6px; }
    .principle { font-size: 13px; color: #333; font-style: italic; margin-bottom: 12px; background: #f8f9fa; border-left: 3px solid #6b7280; padding: 8px 10px; }
    .footer { max-width: 860px; margin: 24px auto; color: #666; font-size: 12px; text-align: center; line-height: 1.6; }
    """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JLF-SET Demo Preview — {_esc(title)}</title>
<style>{css}</style>
</head>
<body>
<div class="header">
  <h1>JLF-SET - Client Demo Preview</h1>
  <p>JLF Social Engineering Toolkit — {_esc(title)}</p>
  <p>Website: <a href="https://jakelo.ai/">https://jakelo.ai/</a></p>
  <p><strong>SIMULATED &amp; EDUCATIONAL USE ONLY.</strong> This page is 100% offline and self-contained. It makes zero network connections.</p>
</div>
<div class="wrap">
  {body_html}
</div>
<div class="footer">
  You are responsible for your actions. This tool is for demo and educational use only.<br>
  DO NOT USE IT TO ATTACK ANYONE. BE A GOOD HACKER AND HELP OTHERS. DO NOT EXPLOIT THOSE WHO TRUST YOU.<br>
  <a href="https://jakelo.ai/">https://jakelo.ai/</a>
</div>
</body>
</html>
"""
