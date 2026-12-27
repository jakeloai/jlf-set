# JLF-SET — JLF Social Engineering Toolkit

**Website:** https://jakelo.ai/

> **You are responsible for your actions.**
> **This tool is for demo and educational use only.**
> **DO NOT USE IT TO ATTACK ANYONE. BE A GOOD HACKER AND HELP OTHERS.**
> **DO NOT EXPLOIT THOSE WHO TRUST YOU.**

JLF-SET is an **offline, menu-driven human psychology persuasion simulator** built by Jake Lo — designed for **live client demos and security awareness education**.

Its mission: stand in front of a client who says *"I'm smart — I'd never fall for a scam"*, and show them — in real time, on a screen or their phone — how skilled attackers use human psychology to move a normal person from **reading a message → thinking about it → wanting an outcome → taking their time to talk themselves into it → taking the action**.

**Delivery scope:** Email and Message (**SMS / IM chat**) ONLY. **No physical vectors.** No AI APIs. No internet required. Plain text terminal interface (no banners, no ANSI colors).

---

## 1. Install (Run `jlf-set` From Anywhere)

**Requirements:** Python **3.8+** (pure Python standard library — nothing to `pip install`). Runs on Kali Linux, Linux and macOS.

Unzip the package, enter the folder, and run the installer:

```bash
unzip JLF-SET.zip
cd jlf-set
sudo ./install.sh
```

Once installed, open a terminal in **any directory** and type:

```bash
jlf-set
```

**User-only install (no sudo needed):**

```bash
bash install.sh --user
```

This installs to `~/.local/share/jlf-set` with launcher `~/.local/bin/jlf-set`. If `~/.local/bin` is not in your PATH, add `export PATH="$HOME/.local/bin:$PATH"` to your `~/.bashrc` or `~/.zshrc`.

**Uninstall:**

```bash
sudo ./uninstall.sh          # system-wide install
bash uninstall.sh --user     # user-only install
```

**Run directly without installing (optional):**

```bash
python3 jlf-set.py
```

On Windows (run directly with Python, no `install.sh` needed):

```powershell
python jlf-set.py
```

At startup, read the ethics notice and press **ENTER** to enter the main menu (or type `EXIT` to quit).

**Where outputs go:** When launched via `jlf-set`, outputs are saved to `./output/` inside your current working directory. Use `--outdir /path/to/folder` to choose a custom output location.

---

## 2. Navigation Rules

- **Main menu:** numbers `1`–`9` choose a module; `0` (or `exit` / `quit`) exits JLF-SET.
- **Every submenu and result screen:** type **`99`** to immediately return to the **Main Menu** — no matter how many levels deep you are, `99` takes you straight back in one step.
- **Inside option pickers:** press **ENTER** (or `0`) to auto-pick a strong match for that step; `R` randomizes that step.

Main menu items:

```text
[ 1] Email Scenario Builder
[ 2] SMS / Text Message Scenario Builder
[ 3] Chat / IM Script Builder (WhatsApp, Telegram, Messenger style)
[ 4] 5-Stage Persuasion Sequence (Read → Think → Want → Time → Act)
[ 5] Client Demo Presets (For Skeptical 'I Won't Get Scammed' Clients)
[ 6] Random / Surprise Me (Auto Psychology Combo)
[ 7] Browse All 20 Human Situation Families (160 Scenarios)
[ 8] Psychology Engine Reference (20 Gaps, 12 Mindsets, 8 Doubt Tools)
[ 9] Load Saved Blueprint
[ 0] Exit JLF-SET
```

---

## 3. Full Human Scenario Coverage (20 Families / 160 Scenarios)

JLF-SET ships with **20 human situation families** containing **160 hand-written scenario seeds** (`data/scenarios.json`), each with formal hooks, spoken chat hooks, subjects, context and desire triggers:

1. Financial Security & Account Freeze
2. Payments, Invoices & Vendor Updates
3. Tax, Government & Legal Notices
4. Workplace, Executive & Authority
5. Logistics, Delivery & Shopping
6. Account, IT & Digital Access
7. Investment, Crypto & Wealth Opportunity
8. Family, Kinship & Personal Emergencies
9. Romance, Companionship & Emotional Bonds
10. Career, Job & Business Growth
11. Health, Insurance & Medical
12. Charity, Community & Social Obligation
13. Nostalgia, Old Friends & Social Ties
14. Curiosity, Secrets & Exclusive Information
15. Vanity, Status & Recognition
16. Scarcity, Deals & Bargain Psychology
17. Justice, Disputes & Fairness
18. Skills, Education & Self-Improvement
19. Lifestyle, Luxury & Exclusive Experiences
20. Property, Landlord & Everyday Local Matters

---

## 4. Full Human Psychology Engine Coverage

Each scenario is crossed with five layers of psychological drivers:

### A. 20 Human Gaps (Core Motivations & Needs)
Control & Certainty · Pride & Self-Validation · Duty & Protection · Hope & Upside · Trust & Procedure · Connection & Reciprocity · Relief & Peace of Mind · Curiosity & Insider Advantage · Greed & Quick Profit · Loss Aversion & FOMO · Vanity & Flattery · Social Proof & Herd Behavior · Reciprocity & Indebtedness · Guilt & Conscience · Convenience & Laziness · Justice & Fairness · Taboo & Forbidden Fruit · Desire & Attraction · Mastery & Competence · Nostalgia & Sentimentality

### B. 12 Core Mindsets at the Moment of Action
1. Sovereignty Mindset
2. Pre-Possession Mindset
3. Anticipation Mindset
4. Sunk Redemption Mindset
5. Tunnel Mindset
6. Bond & Loyalty Mindset
7. Sealed Secret Mindset
8. Scarcity / FOMO Mindset
9. Certainty-Seeking Mindset
10. Obligation / Indebtedness Mindset
11. Expert Confidence Mindset
12. Justice / Righteousness Mindset

### C. 8 Doubt Translators (How Hesitation Dissolves)
1. Insider vs Outsider Knowledge
2. Don't Overthink / Self-Blame Shift
3. Procedure Absorbs Responsibility
4. Tomorrow Promise / Pain Delay
5. Social Proof Normalization
6. Safety-Net / Reversibility Frame
7. Consistency Pull ('You're Not a Quitter')
8. Flattery Dissolve (Turning Suspicion into Vanity)

### D. 5 Target Personas & Framing Controls
OG Self-Made Controller · Self-Proclaimed Skeptic/Analyst · Duty-Bound Protector · Command Decision-Maker · Offline Traditionalist — crossed with **3 Pressure Levels**, **3 Autonomy Framings**, and **4 Simulated Action Endpoints** (Test Link, Simulated Portal, Reply Keyword, or Phone Call-Back).

---

## 5. Jake Lo's 5-Stage Persuasion Model

JLF-SET treats persuasion like professional marketing, not a single blunt email:

1. **READ** — Win the open and the first line. Personal relevance, no pattern-match to "scam template".
2. **THINK** — Supply context, reference detail and internal logic. Get the target reasoning *inside* the frame.
3. **WANT** — Shift from information to emotional desire: relief, gain, pride, protection.
4. **GIVE THEM TIME** — Step back. Removing pressure drops reactance and lets the target talk *themselves* into acting.
5. **ACT** — Deliver one clear, frictionless ask when the internal yes has already formed.

Menu option `4` generates a full **5-touch sequence** over Email, SMS or IM, including timing schedules. For live presentations, the output notes how to compress the 6-day cadence into a **5-minute live demo**.

---

## 6. Client Demo Presets & Non-Interactive Runs

Menu `5` includes 8 ready-to-present demo profiles (e.g. *The Confident CEO*, *The Offline OG Business Owner*, *The "I Never Click Links" Guy*).

From the terminal (after installing), you can run a preset directly:

```bash
jlf-set --list-presets
jlf-set --preset offline_og_owner
jlf-set --preset never_click_links --seed 42
jlf-set --outdir ~/demos --preset confident_ceo
```

---

## 7. What Every Run Produces

Every generation saves a timestamped folder inside `output/`:

- `demo_output.txt` — clean text output (Email with Subject A/B options; SMS with 3 variants and character/segment counts; IM multi-bubble chat scripts with director timing notes and 4 reply branches).
- `preview.html` — **offline, self-contained visual preview** in a clean white business layout. Links inside simulated messages use `#demo` placeholders — clicking them makes **zero network connections**.
- `psychology_report.md` — psychological breakdown, predicted inner monologue, persona blind spot, and **presenter talking points**.
- `blueprint.json` — the exact parameter combination. Load it via menu `9` to re-run or tweak a single dial.

---

## 8. Customizing Copy

All text banks live in plain JSON inside `data/`:

- `data/scenarios.json` — 20 families, 160 scenarios, hooks, chat_hooks, subjects, contexts, want lines, closers
- `data/psychology.json` — 20 gaps, 12 mindsets, 8 translators, personas, pressure, autonomy, endpoints, funnel stages, objection branches
- `data/demos.json` — client demo presets

If you installed system-wide to `/opt/jlf-set`, edit `/opt/jlf-set/data/*.json` directly (or edit your source folder and re-run `sudo ./install.sh`).

---

## Ethical Reminder

JLF-SET exists to prove to clients that human confidence is not a security control — and to make awareness training genuinely stick. Use it only with client authorization or in your own educational demos.

**You are responsible for your actions. This tool is for demo and educational use only. DO NOT USE IT TO ATTACK ANYONE. BE A GOOD HACKER AND HELP OTHERS. DO NOT EXPLOIT THOSE WHO TRUST YOU.**
