"""Build the all-in-one Google Colab notebook (and, optionally, a data zip).

    python colab/build_colab.py              # writes colab/LootBoxAudit_Colab.ipynb
    python colab/build_colab.py --with-data  # also writes dist/lootaudit_data.zip (PRIVATE)

The notebook carries a zipped copy of the project's code, config and codebook
inside it, so it runs in Colab with no GitHub access and no other files.
Rebuild it whenever the code, config/sources.json or the codebook changes;
the notebook prints the commit it was built from so you can tell if it's stale.

What goes into the notebook: scrapers/, coding/, analysis/, tests/, config/,
codebook/ (minus the hand-coding files), run_pipeline.py, requirements.txt,
pyproject.toml, LICENSE. Never .env, data/, or anything gitignored.

--with-data zips data/ (raw captures included) so you can upload it to Colab
and rerun coding and analysis without collecting again. That zip holds raw
evidence: keep it private (dist/ is gitignored) and don't share it.
"""

from __future__ import annotations

import base64
import io
import json
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "colab" / "LootBoxAudit_Colab.ipynb"
DATA_ZIP = ROOT / "dist" / "lootaudit_data.zip"

CODE_DIRS = ["scrapers", "coding", "analysis", "tests", "config", "codebook"]
CODE_FILES = ["run_pipeline.py", "requirements.txt", "pyproject.toml", "LICENSE"]
# Hand-made or run-specific files live on Drive, not in the bundle.
EXCLUDE = {"config/publisher_seeds.csv", "codebook/validation_sample.csv", "codebook/validation_report.md"}
SKIP_PARTS = {"__pycache__", ".pytest_cache", ".ipynb_checkpoints"}


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def bundle_files() -> list[Path]:
    files = [ROOT / f for f in CODE_FILES if (ROOT / f).exists()]
    for d in CODE_DIRS:
        for p in sorted((ROOT / d).rglob("*")):
            rel = p.relative_to(ROOT).as_posix()
            if p.is_file() and rel not in EXCLUDE and not SKIP_PARTS & set(p.parts) and p.suffix != ".pyc":
                files.append(p)
    return files


def make_bundle() -> tuple[str, dict]:
    buf = io.BytesIO()
    files = bundle_files()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in files:
            zf.write(p, p.relative_to(ROOT).as_posix())
    commit = git("rev-parse", "--short", "HEAD") or "unknown"
    dirty = bool(git("status", "--porcelain", "--", *CODE_DIRS, *CODE_FILES))
    info = {"built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "commit": commit + ("+uncommitted changes" if dirty else ""), "files": len(files)}
    return base64.b64encode(buf.getvalue()).decode("ascii"), info


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text: str, form: bool = False) -> dict:
    meta = {"cellView": "form"} if form else {}
    return {"cell_type": "code", "metadata": meta, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


def cells(bundle: str, info: dict) -> list[dict]:
    return [
        md("""
# Loot Box Odds Disclosure Audit — the whole pipeline in Google Colab

This one notebook runs every step of the project: best-seller charts → store pages → publisher sites → Wayback archiving → automated coding → validation sample and report → RQ1–RQ3 tests → figures and the site table → the App Store pilot. It is the same code as the repository (`run_pipeline.py` and the `scrapers/`, `coding/` and `analysis/` packages), packed inside the notebook, so **you don't need GitHub access or any other file**.

**How to open it:** in Colab choose **File → Upload notebook** and pick `LootBoxAudit_Colab.ipynb`. Then run the cells in order (**Runtime → Run all** is safe: nothing contacts a store or publisher site until you tick `COLLECT`).

**Read before collecting:**

- **Nothing is collected unless you tick `COLLECT`** in Settings. With it unticked, the notebook only codes and analyses data that is already in your Drive folder (or a data zip you upload).
- **Stores stay locked until you decide.** A store is collected only if `terms_allow_automation` is `true` in `config/sources.json`. The copy inside this notebook is the one from when it was built; to change it, edit the file on your laptop and rebuild the notebook (`python colab/build_colab.py`).
- **One snapshot date.** On the real run every collection step must happen on `SNAPSHOT_DATE`. The notebook refuses to collect on another day unless `TEST_RUN` is ticked.
- **Location.** Colab machines are usually in the US, so publisher sites that pick content by IP address serve their US version. The run record logs the machine's country. App Store and Steam requests aren't affected (market is a parameter).
- **Raw captures are private.** They're saved to your own Drive folder. Don't share it or move it to a shared drive.
- **Sessions end** after ~90 minutes idle (12 hours at most). Everything is on Drive after each step: after a disconnect, rerun the setup cells and carry on from the interrupted step.
"""),
        md("""
## Before collecting: add one secret

Only needed when `COLLECT` is ticked. Open the **key icon (Secrets)** in Colab's left sidebar, add `SCRAPER_CONTACT` (the contact address the scrapers put in their User-Agent), and turn on "Notebook access". It is never printed or saved in the notebook.
"""),
        md("## 1. Settings"),
        code("""
SNAPSHOT_DATE = ""          #@param {type:"string"}
COLLECT = False             #@param {type:"boolean"}
TEST_RUN = True             #@param {type:"boolean"}
CHART_LIMIT = 5             #@param {type:"integer"}
REQUEST_DELAY_SECONDS = 3   #@param {type:"number"}
DRIVE_FOLDER = "Capstone/Loot Box Audit"  #@param {type:"string"}

# SNAPSHOT_DATE: YYYY-MM-DD. Required for collecting (and on the real run it must be
#   today). Leave blank to analyse existing data: it's then read from the charts file.
# DRIVE_FOLDER: folder inside My Drive that holds (or will hold) data/, figures/ etc.
#   Use "/" for subfolders. It can be your copy of the whole project folder.
# COLLECT: tick to let the collection steps contact stores and publisher sites.
# TEST_RUN: only matters when COLLECT is ticked. Charts are capped at CHART_LIMIT titles,
#   the date check is skipped, and results go to a separate "<DRIVE_FOLDER>-test" folder
#   so they can never mix with the real snapshot. Untick it on the snapshot date.
# REQUEST_DELAY_SECONDS: 3 = 20 requests a minute per site, Apple's stated limit. Don't lower it.
"""),
        md("## 2. Connect Google Drive\n\nEverything the pipeline writes is saved here, because a Colab machine's files are deleted when the session ends."),
        code("""
import os, sys
from pathlib import Path

try:
    import google.colab  # noqa: F401
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

if IN_COLAB:
    from google.colab import drive
    drive.mount("/content/drive")
    STORE = Path("/content/drive/MyDrive") / (DRIVE_FOLDER.strip("/") + ("-test" if COLLECT and TEST_RUN else ""))
    REPO = Path("/content/lootaudit")
else:
    # Outside Colab (e.g. testing on a laptop) the data stays inside the unpacked code folder.
    REPO = Path(os.environ.get("LOOTAUDIT_WORKDIR", "lootaudit_colab_run")).resolve()
    STORE = REPO
STORE.mkdir(parents=True, exist_ok=True)
print("Results will be saved in", STORE)
"""),
        md(f"""
## 3. Unpack the code

The project's code, config and codebook are packed inside the next cell (it's collapsed because it's one long line of text). Built **{info['built_at'][:10]}** from commit **`{info['commit']}`** ({info['files']} files). If you've changed the code since, rebuild the notebook on your laptop with `python colab/build_colab.py` and upload it again.

The code is unpacked fresh each time; your Drive data is never touched by this cell.
"""),
        code(f"""
#@title Code bundle (double-click to show) {{ display-mode: "form" }}
BUNDLE_INFO = {json.dumps(info)}
BUNDLE = "{bundle}"
""", form=True),
        code("""
import base64, io, shutil, zipfile

if IN_COLAB and REPO.exists():
    # Remove the old code but leave the links to Drive alone (the link step recreates them).
    for p in sorted(REPO.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if p.is_symlink():
            p.unlink()
    shutil.rmtree(REPO)
REPO.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(io.BytesIO(base64.b64decode(BUNDLE))) as zf:
    zf.extractall(REPO)
for d in ["data/raw", "data/interim", "data/processed", "figures", "site/data"]:
    (REPO / d).mkdir(parents=True, exist_ok=True)

os.chdir(REPO)
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
COMMIT = BUNDLE_INFO["commit"]
print(f"Unpacked {BUNDLE_INFO['files']} files (commit {COMMIT}) into {REPO}")
"""),
        md("## 4. Install the libraries\n\nTakes a minute or two. `jupyter` and `pytest` are skipped because Colab already has them (reinstalling a notebook server can break the session). Playwright's browser is only installed when `COLLECT` is ticked, because only the console store collectors use it. A CJK font (Noto Sans CJK) is installed so Korean game titles show in the figures instead of empty boxes."),
        code("""
import subprocess
reqs = [l for l in (REPO / "requirements.txt").read_text().splitlines()
        if l.strip() and not l.startswith(("jupyter", "pytest", "#"))]
(REPO / "colab_requirements.txt").write_text("\\n".join(reqs) + "\\n")
subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "-r", str(REPO / "colab_requirements.txt")], check=True)
if IN_COLAB:  # Korean (and other CJK) game titles in the figures need a CJK font
    subprocess.run("apt-get -qq install -y fonts-noto-cjk > /dev/null", shell=True, check=False)
if COLLECT and IN_COLAB:
    subprocess.run("playwright install --with-deps chromium > /dev/null", shell=True, check=True)
    print("Playwright Chromium installed")
print("Libraries ready")
"""),
        md("""
## 5. Save results to Drive

Replaces the code folder's output locations with links to your Drive folder, so every file the pipeline writes lands on Drive:

| In the code folder | On Drive |
|---|---|
| `data/` (raw captures, interim files, coded dataset) | `data/` |
| `figures/` | `figures/` |
| `site/data/` | `site/data/` |
| `config/publisher_seeds.csv` (you review this by hand) | `config/publisher_seeds.csv` |
| `codebook/validation_sample.csv`, `validation_report.md` | `codebook/` |
| run logs | `logs/` |
"""),
        code("""
LINKED_DIRS = ["data", "figures", "site/data"]
LINKED_FILES = ["config/publisher_seeds.csv", "codebook/validation_sample.csv", "codebook/validation_report.md"]

def link(rel, is_dir):
    local, remote = REPO / rel, STORE / rel
    remote.parent.mkdir(parents=True, exist_ok=True)
    if local.is_symlink():
        local.unlink()
    elif is_dir and local.is_dir():
        for src in local.rglob("*"):  # copy placeholders without overwriting Drive copies
            dst = remote / src.relative_to(local)
            if src.is_dir():
                dst.mkdir(parents=True, exist_ok=True)
            elif not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        shutil.rmtree(local)
    elif local.is_file():
        if not remote.exists():
            shutil.copy2(local, remote)
        local.unlink()
    if is_dir:
        remote.mkdir(parents=True, exist_ok=True)
    local.parent.mkdir(parents=True, exist_ok=True)
    local.symlink_to(remote, target_is_directory=is_dir)

if IN_COLAB:
    for rel in LINKED_DIRS:
        link(rel, True)
    for rel in LINKED_FILES:
        link(rel, False)
    print("Linked to Drive:", ", ".join(LINKED_DIRS + LINKED_FILES))
else:
    print("Not in Colab: results stay in", STORE)
LOGS = STORE / "logs"
LOGS.mkdir(exist_ok=True)
"""),
        md("""
## 6. Optional: bring in data you already collected

To code and analyse data collected earlier (for example the 22 November App Store pilot) without collecting again, build the data zip on your laptop with `python colab/build_colab.py --with-data`, tick `UPLOAD_DATA_ZIP` below and pick `dist/lootaudit_data.zip`. It's unpacked into your Drive folder's `data/`; files already there are kept. You only need to do this once per Drive folder.

The zip contains raw captures, so keep it private.
"""),
        code("""
UPLOAD_DATA_ZIP = False  #@param {type:"boolean"}

def unpack_data_zip(path):
    with zipfile.ZipFile(path) as zf:
        added = 0
        for name in zf.namelist():
            if not name.startswith("data/") or name.endswith("/") or ".." in name:
                continue
            dst = STORE / name
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(zf.read(name))
                added += 1
    print(f"Added {added} files to {STORE / 'data'} (existing files kept)")

if UPLOAD_DATA_ZIP:
    if IN_COLAB:
        from google.colab import files
        uploaded = files.upload()
        for name in uploaded:
            unpack_data_zip(name)
            os.remove(name)
    elif os.environ.get("LOOTAUDIT_DATA_ZIP"):
        unpack_data_zip(os.environ["LOOTAUDIT_DATA_ZIP"])
print("Files in data/:", sum(1 for p in (STORE / "data").rglob("*") if p.is_file()))
"""),
        md("## 7. Set the environment and record the run\n\nThe scrapers read their settings from environment variables (`.env` isn't used here). The run record (commit, machine country, each store's terms decision) is appended to `logs/run_environment.jsonl` on Drive for the Methods section. The country lookup sends only this machine's IP address to ipinfo.io, and only when collecting."),
        code("""
import json, platform
from datetime import date, datetime, timezone
import pandas as pd

charts_csv = STORE / "data" / "interim" / "charts.csv"
if not SNAPSHOT_DATE and COLLECT:
    raise ValueError("Set SNAPSHOT_DATE in Settings (YYYY-MM-DD) before collecting.")
if not SNAPSHOT_DATE and charts_csv.exists():
    SNAPSHOT_DATE = str(pd.read_csv(charts_csv, encoding="utf-8-sig")["snapshot_date"].iloc[0])
    print("SNAPSHOT_DATE read from the charts file:", SNAPSHOT_DATE)
if SNAPSHOT_DATE:
    date.fromisoformat(SNAPSHOT_DATE)
    os.environ["SNAPSHOT_DATE"] = SNAPSHOT_DATE
else:
    print(f"No data in {STORE / 'data'} yet and COLLECT is off, so there's nothing to code or analyse. "
          "Check DRIVE_FOLDER, upload a data zip in step 6, or tick COLLECT. The later steps will skip.")
os.environ["REQUEST_DELAY_SECONDS"] = str(REQUEST_DELAY_SECONDS)
if COLLECT and TEST_RUN and CHART_LIMIT:
    os.environ["CHART_LIMIT"] = str(CHART_LIMIT)
else:
    os.environ.pop("CHART_LIMIT", None)
if COLLECT:
    contact = None
    if IN_COLAB:
        from google.colab import userdata
        try:
            contact = userdata.get("SCRAPER_CONTACT")
        except Exception:
            pass
    contact = contact or os.environ.get("SCRAPER_CONTACT")
    if not contact:
        raise ValueError("Add the SCRAPER_CONTACT secret (key icon in the left sidebar) before collecting.")
    os.environ["SCRAPER_CONTACT"] = contact
    del contact

location = {}
if COLLECT:
    import requests
    try:
        where = requests.get("https://ipinfo.io/json", timeout=10).json()
        location = {k: where.get(k) for k in ("country", "region", "city", "org")}
    except Exception as exc:
        location = {"error": str(exc)}

sources = json.loads((REPO / "config" / "sources.json").read_text(encoding="utf-8"))
gate = {name: {"terms_allow_automation": cfg.get("terms_allow_automation"), "verified": cfg.get("verified")}
        for name, cfg in sources.items() if isinstance(cfg, dict) and "terms_allow_automation" in cfg}
record = {"recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "commit": COMMIT,
          "snapshot_date": SNAPSHOT_DATE, "collect": COLLECT, "test_run": TEST_RUN,
          "chart_limit": os.environ.get("CHART_LIMIT"), "python": platform.python_version(),
          "machine_location": location, "sources": gate}
with (LOGS / "run_environment.jsonl").open("a", encoding="utf-8") as fh:
    fh.write(json.dumps(record) + "\\n")

print("SNAPSHOT_DATE =", SNAPSHOT_DATE, "| COLLECT =", COLLECT, "| TEST_RUN =", TEST_RUN,
      "| CHART_LIMIT =", os.environ.get("CHART_LIMIT", "none"))
if location:
    print("Machine location:", location)
for name, g in gate.items():
    status = "UNLOCKED" if g["terms_allow_automation"] is True else "locked (tracker fallback)"
    print(f"  {name:12} {status:28} verified={g['verified']}")
"""),
        md("## 8. Step runner\n\n`run_step(\"charts\")` runs `python run_pipeline.py charts`, shows its output as it goes and appends it to `logs/<step>.log` on Drive. Collection steps are skipped unless `COLLECT` is ticked, and refuse to run if today (UTC) isn't `SNAPSHOT_DATE`, unless `TEST_RUN` is ticked."),
        code("""
COLLECTION_STEPS = {"charts", "stores", "crawl", "archive"}

def run_step(step, *args):
    if step in COLLECTION_STEPS:
        if not COLLECT:
            print(f"Skipped '{step}': tick COLLECT in Settings to contact stores and publisher sites.")
            return
        today = datetime.now(timezone.utc).date().isoformat()
        if not TEST_RUN and today != SNAPSHOT_DATE:
            raise RuntimeError(f"Today (UTC) is {today}, but SNAPSHOT_DATE is {SNAPSHOT_DATE}. "
                               "Collection steps run only on the snapshot date.")
    log = LOGS / f"{step}{'_' + '-'.join(args) if args else ''}.log"
    command = [sys.executable, "run_pipeline.py", step, *args]
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    with log.open("a", encoding="utf-8") as fh:
        fh.write(f"\\n=== {started} | {' '.join(command[1:])} | commit {COMMIT} ===\\n")
        proc = subprocess.Popen(command, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace", env=env)
        for line in proc.stdout:
            print(line, end="")
            fh.write(line)
        proc.wait()
        fh.write(f"=== exit code {proc.returncode} ===\\n")
    if proc.returncode != 0:
        raise RuntimeError(f"{step} failed (exit code {proc.returncode}); see {log}")
    print(f"Done. Log: {log}")

def have(rel):
    return (REPO / rel).exists()
"""),
        md("## 9. Offline checks\n\nRuns the project's tests on made-up inputs (no network). If these fail, stop and fix the code before collecting."),
        code("""
result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                        cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
print(result.stdout[-3000:] or result.stderr[-3000:])
"""),
        md("""
---
# Collection

These cells contact external sites and do nothing unless `COLLECT` is ticked.

## Stage 1 — Best-seller charts

Locked stores fall back to a chart-tracker export. Put those files in **`data/interim/tracker_charts/` in your Drive folder** first, named `<platform>_<market>.csv` (see `config/README.md`).
"""),
        code('run_step("charts")'),
        md("## Stage 2 — Store pages\n\nApp Store via the iTunes Lookup API; Steam via the appdetails API; consoles via Playwright on public product pages (only for unlocked stores)."),
        code('run_step("stores")'),
        md("""
## Build the publisher seed list, then review it by hand

`seeds` writes `config/publisher_seeds.csv` in your Drive folder. It never overwrites a file that already exists, and it doesn't contact any site.

**Review it before crawling:** download it from Drive, edit it in Excel or a text editor, set `reviewed` to `yes` on each row you keep, and upload it back to the same place with the same name. (Opening it in Google Sheets makes a separate Sheets file, which the crawler won't read.) Remove storefront, social-media and link-shortener URLs, and add a publisher's support site if the store didn't list one.
"""),
        code("""
if have("data/interim/charts.csv"):
    run_step("seeds")
else:
    print("No charts yet: run the charts step first.")
"""),
        md("## Stage 3 — Publisher sites, one market at a time\n\nEach market is its own run so a disconnect costs at most one market. Results are merged into `data/interim/publisher_pages.jsonl` after each run; rerunning a market replaces only that market's pages. Remember: publisher sites see the machine location recorded above."),
        code('run_step("crawl", "KR")'),
        code('run_step("crawl", "GB")'),
        code('run_step("crawl", "US")'),
        code('run_step("crawl", "BE")'),
        md("## Archive odds pages to the Wayback Machine\n\nAlready-archived URLs are skipped, so rerun this if it's interrupted."),
        code('run_step("archive")'),
        md("""
---
# Coding, validation and analysis

These steps don't contact any site and can be run on any day.

## Automated coding

Applies the keyword dictionary and rules, and computes the Public Disclosure Index → `data/processed/coded_units.csv`. High `unknown` shares point to collection gaps (for example, no publisher crawl yet), not findings.
"""),
        code("""
if have("data/interim/charts.csv"):
    run_step("code")
    coded = pd.read_csv(REPO / "data/processed/coded_units.csv", dtype={"store_id": str})
    codes = ["lootbox_present", "odds_disclosed", "store_label_random_items", "odds_in_market_language"]
    display(pd.concat({c: coded.groupby("market")[c].value_counts().unstack(fill_value=0) for c in codes}, axis=1))
else:
    print("No charts yet: collect, or upload a data zip in step 6.")
"""),
        md("## Validation sample (20%)\n\nDraws a stratified 20% sample (by market and platform, fixed seed) into `codebook/validation_sample.csv` on Drive. It won't redraw if the file exists, because it may already be hand-coded."),
        code("""
if have("codebook/validation_sample.csv"):
    print("Sample already drawn:", STORE / "codebook" / "validation_sample.csv")
elif have("data/processed/coded_units.csv"):
    run_step("sample")
"""),
        md("**Hand-code the sample now:** download `codebook/validation_sample.csv` from Drive, fill in the `hand_*` columns from the archived evidence *without looking at the automated codes*, and upload it back to the same place with the same name. Then run the next cell. Until then it reports that no hand codes are entered."),
        code("""
if have("codebook/validation_sample.csv"):
    run_step("validate")
"""),
        md("""
## Analysis (RQ1–RQ3)

- **RQ1** prevalence and completeness by regime and platform: pairwise Fisher's exact tests (Holm), a Monte Carlo exact test, Kruskal–Wallis on the index.
- **RQ2** findability and presentation: Kruskal–Wallis on clicks to odds; presentation tables.
- **RQ3** same title across markets: Cochran's Q, McNemar, Friedman, Wilcoxon, and a logistic regression clustered by title.

Unknown codes are dropped from each test. A test that can't run on the current data (for example, before the publisher crawl every `odds_disclosed` is unknown) prints why instead of stopping the notebook.
"""),
        code("""
import importlib
from analysis import stats
importlib.reload(stats)

def attempt(label, fn):
    try:
        return fn()
    except Exception as exc:
        print(f"{label}: could not run on this data ({type(exc).__name__}: {exc})")

df = pd.read_csv(REPO / "data/processed/coded_units.csv", dtype={"store_id": str}) if have("data/processed/coded_units.csv") else None
if df is None:
    print("Run the coding step first.")
else:
    r1 = attempt("RQ1", lambda: stats.rq1(df))
    if r1:
        print("RQ1 — prevalence by regime and platform")
        display(r1["by_regime"], r1["by_platform"])
        print("Exact test, regime:", r1["exact_regime"])
        print("Exact test, platform:", r1["exact_platform"])
        display(r1["pairwise_regime"], r1["pairwise_platform"])
        print("PDI by regime:", r1["pdi_kruskal_regime"])
        print("PDI by platform:", r1["pdi_kruskal_platform"])
"""),
        code("""
if df is not None:
    r2 = attempt("RQ2", lambda: stats.rq2(df))
    if r2:
        print("RQ2 — findability and presentation")
        print(r2["clicks_kruskal_regime"])
        display(r2["clicks_summary"])
        for name, table in r2["presentation_tables"].items():
            print(name); display(table)
"""),
        code("""
if df is not None:
    r3 = attempt("RQ3", lambda: stats.rq3(df))
    if r3:
        print("RQ3 — same title across markets")
        print("Titles in all markets (binary):", r3["n_titles_binary"], "| (PDI):", r3["n_titles_pdi"])
        for key in ("cochrans_q", "friedman_pdi"):
            if key in r3: print(key, r3[key])
        for key in ("mcnemar_pairwise", "wilcoxon_pairwise"):
            if key in r3: display(r3[key])
        logit = r3["logit"]
        print(logit if isinstance(logit, str) else logit.summary())
"""),
        md("## Figures and the site table\n\nWrites PNG and SVG figures to `figures/` and the public results table to `site/data/coded_units.csv`."),
        code("""
from IPython.display import Image
if have("data/processed/coded_units.csv"):
    run_step("figures")
    run_step("site")
    for png in sorted((REPO / "figures").glob("*.png")):
        if not png.name.startswith("pilot_"):
            print(png.name); display(Image(str(png)))
"""),
        md("""
## App Store pilot

The store-listing-only analysis used for the peer-review draft (`notebooks/06_pilot_app_store.ipynb`). It needs iOS charts and store pages; it isn't the study's main analysis, because the full codes need the publisher crawl. Writes `data/processed/pilot_*` and `figures/pilot_*`.
"""),
        code("""
if have("data/interim/charts.csv") and have("data/interim/store_pages.jsonl"):
    from analysis import pilot
    importlib.reload(pilot)
    out = attempt("Pilot", pilot.main)
    if out:
        print(out["units"], "title-market units")
        display(out["summary"].set_index("market").filter(like="_share").round(3).T)
        print(json.dumps(out["tests"], indent=2, default=float))
        display(pd.DataFrame(out["advisories"], columns=["advisory", "count"]))
        for p in out["figures"]:
            if p.endswith(".png"):
                display(Image(p))
else:
    print("Needs charts and store pages: collect, or upload a data zip in step 6.")
"""),
        md("""
---
# Download the results

Zips the publishable outputs (coded dataset, pilot tables, figures, site table, validation files, logs) into your Drive folder so you can copy them into the repo on your laptop. Tick `DOWNLOAD_RESULTS` to also download the zip to this computer. Raw captures and full scraped text are left out on purpose; they stay private on Drive.
"""),
        code("""
DOWNLOAD_RESULTS = False  #@param {type:"boolean"}
from datetime import datetime as _dt
out_zip = STORE / f"lootaudit_results_{_dt.now().strftime('%Y%m%d_%H%M')}.zip"
include = ["data/processed", "figures", "site/data", "codebook/validation_sample.csv",
           "codebook/validation_report.md", "config/publisher_seeds.csv", "logs",
           "data/interim/charts.csv", "data/interim/charts_status.csv", "data/interim/archives.csv"]
with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
    for rel in include:
        p = STORE / rel
        for f in ([p] if p.is_file() else sorted(p.rglob("*")) if p.is_dir() else []):
            if f.is_file():
                zf.write(f, f.relative_to(STORE).as_posix())
print("Saved", out_zip)
if IN_COLAB and DOWNLOAD_RESULTS:
    from google.colab import files
    files.download(str(out_zip))
"""),
        md("""
## After the run

1. Unzip the results into your local repo (same folder names), or copy the Drive folder down with Google Drive for desktop.
2. Run notebooks `01`–`05` locally, top to bottom; they're the documented record and read the same files.
3. Commit derived files only. `data/raw/` stays gitignored and private.

## Wrong turns

Record any failed attempts here, with what went wrong and what you changed (for example: a store that blocked the Colab machine, a disconnect that cut a crawl short, a location problem).
"""),
    ]


def build_data_zip() -> None:
    DATA_ZIP.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with zipfile.ZipFile(DATA_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted((ROOT / "data").rglob("*")):
            if p.is_file() and p.name != ".gitkeep":
                zf.write(p, p.relative_to(ROOT).as_posix())
                n += 1
    print(f"Wrote {DATA_ZIP} ({n} files, {DATA_ZIP.stat().st_size / 1e6:.1f} MB). PRIVATE: contains raw captures.")


def main() -> None:
    bundle, info = make_bundle()
    nb = {"cells": cells(bundle, info),
          "metadata": {"colab": {"provenance": [], "name": OUT.name},
                       "kernelspec": {"name": "python3", "display_name": "Python 3"},
                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 0}
    OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1e3:.0f} KB, {info['files']} files, commit {info['commit']})")
    if "--with-data" in sys.argv:
        build_data_zip()


if __name__ == "__main__":
    main()
