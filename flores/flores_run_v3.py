#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TANDA FLORES AMPLIAT a la Felícia — v3, 13/12/2026 (igual que la v1, però reaprofita clam_run_v11.py: desa les mostres a ~/resultats/mostres_clam/, un fitxer per model, i revisa els comptadors)
Vuit direccions que el CLAM no mesura: alemany, francès, italià i portuguès, cap al català i des del català.
Mateix procediment que el CLAM: harness ai-eval-catalan de Softcatalà, tasques catalan_bench_flores_* de lm-eval,
400 primeres frases de FLORES devtest, COMET Unbabel/wmt22-comet-da, servidor amb --reasoning off i -c 8192.
Reaprofita ~/guions/clam_run_v11.py (servir, registrar, cridar el harness, desar les mostres).

El harness només admet quatre direccions. Aquest guió hi aplica un pedaç de dues insercions a model.py
(còpia prèvia a model.py.pre-flores-20261208):
  1. camps d'origen de FLORES per a de, fr, it i pt;
  2. la variable d'entorn FLORES_TASKS, si existeix, substitueix la llista de direccions.
Sense la variable, el harness es comporta exactament com abans.

Els resultats van a fitxers propis (evals/flores8_*.json): no toquen els JSON del CLAM.

Ús a la Felícia:
  python3 flores_run_v3.py --pedac          aplica el pedaç (una sola vegada) i mostra què ha canviat
  python3 flores_run_v3.py --check          verificació, no executa res
  python3 flores_run_v3.py --prova          prova curta (Qwen4, 8 frases per direcció), resultats a part
  python3 flores_run_v3.py                  bloc 1 (per defecte)
  python3 flores_run_v3.py --models qwen4-35b gemma4-31b      tria i ordre
  python3 flores_run_v3.py --nomes-cap-al-catala              només de, fr, it, pt -> ca
  python3 flores_run_v3.py --resum          taula de resultats
"""
import argparse, glob, importlib.util, json, os, re, shutil, subprocess, sys

_s = importlib.util.spec_from_file_location("clam", os.path.expanduser("~/guions/clam_run_v11.py"))
c = importlib.util.module_from_spec(_s); _s.loader.exec_module(c)
c.OUTDIR = os.path.expanduser("~/resultats/flores_20261208")
MODEL_PY = os.path.join(c.HARNESS, "model.py")
COPIA = MODEL_PY + ".pre-flores-20261208"
MARCA = "# FLORES AMPLIAT (Felícia, 08/12/2026)"
LL = ["de", "fr", "it", "pt"]
CAP = [f"catalan_bench_flores_{l}-ca" for l in LL]
DES = [f"catalan_bench_flores_ca-{l}" for l in LL]
BLOC1 = ["qwen4-35b", "qwen3.8-27b-ud31", "gemma4-31b", "apertus-1.5-8b"]
BLOC2 = ["qwen3.6-35b", "muse-glimmer-30b", "inkling2-mini-low", "gpt-oss-120b", "small4", "alia-2606"]   # v2: l'entrada validada de l'Inkling

PROVA = False
def entrades():
    """Una entrada nova per model, derivada de la del CLAM, amb nom i fitxer de sortida propis."""
    per = {m["name"][:-len("-felicia")]: m for m in c.MODELS}
    out = {}; et = "flores8prova" if PROVA else "flores8"
    for curt in BLOC1 + BLOC2:
        m = json.loads(json.dumps(per[curt]))
        m["name"] = f"{curt}-{et}-felicia"
        m["reg"]["display_name"] = m["name"]
        m["reg"]["output"] = f"evals/{et}_" + re.sub(r"[^a-z0-9]+", "_", curt) + "_felicia.json"
        out[curt] = m
    return out

def pedac():
    src = open(MODEL_PY, encoding="utf-8").read()
    if MARCA in src:
        print("El pedaç ja hi és: no faig res."); return
    L = src.split("\n")
    i_def = [i for i, l in enumerate(L) if l.startswith("def _load_comet_model(")]
    i_arg = [i for i, l in enumerate(L) if re.match(r"^\s*args = parser\.parse_args\(\)\s*$", l)]
    if len(i_def) != 1 or len(i_arg) != 1 or "_FLORES_SOURCE_FIELDS = {" not in src:
        sys.exit(f"No reconec model.py (def: {len(i_def)}, parse_args: {len(i_arg)}): no toco res.")
    if os.path.exists(COPIA): sys.exit(f"Ja existeix {COPIA}: no la sobreescric ni toco res.")
    sang = re.match(r"^(\s*)", L[i_arg[0]]).group(1)
    nou_arg = [f"{sang}{MARCA}: direccions imposades per variable d'entorn",
               f"{sang}if __import__('os').environ.get('FLORES_TASKS'):",
               f"{sang}    args.flores_tasks = __import__('os').environ['FLORES_TASKS'].split(',')"]
    nou_def = [f"{MARCA}: camps d'origen de les direccions noves",
               "_FLORES_SOURCE_FIELDS.update({",
               '    "de": ("sentence_deu_Latn",),',
               '    "fr": ("sentence_fra_Latn",),',
               '    "it": ("sentence_ita_Latn",),',
               '    "pt": ("sentence_por_Latn",),',
               "})", "", ""]
    assert i_arg[0] > i_def[0]
    L[i_arg[0] + 1:i_arg[0] + 1] = nou_arg       # primer el de més avall
    L[i_def[0]:i_def[0]] = nou_def
    shutil.copy2(MODEL_PY, COPIA)
    open(MODEL_PY, "w", encoding="utf-8").write("\n".join(L))
    print(f"Còpia: {COPIA}")
    print(subprocess.run(["diff", COPIA, MODEL_PY], capture_output=True, text=True).stdout)
    r = subprocess.run(["uv", "run", "python", "-m", "py_compile", "model.py"], cwd=c.HARNESS, capture_output=True, text=True)
    print("model.py compila" if r.returncode == 0 else "ERROR: model.py no compila:\n" + r.stderr)
    r = subprocess.run(["grep", "-n", "-A8", "_FLORES_SOURCE_FIELDS = {", MODEL_PY], capture_output=True, text=True)
    print("Diccionari original (ha de tenir el mateix format que les línies afegides):\n" + r.stdout)

def resum():
    E = entrades(); files = []
    print(f"{'model':<20}" + "".join(f"{t.replace('catalan_bench_flores_', ''):>8}" for t in CAP + DES) + f"{'->ca':>8}{'ca->':>8}")
    for curt, m in E.items():
        fn = os.path.join(c.HARNESS, m["reg"]["output"])
        if not os.path.exists(fn): continue
        b = json.load(open(fn, encoding="utf-8")).get("benchmarks", {}).get("flores", {})
        v = [b.get(t, {}).get("comet") for t in CAP + DES]
        mit = lambda x: (f"{sum(x)/len(x):8.4f}" if x and all(y is not None for y in x) else f"{'—':>8}")
        print(f"{curt:<20}" + "".join(f"{y:8.4f}" if y is not None else f"{'—':>8}" for y in v) + mit(v[:4]) + mit(v[4:]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pedac", action="store_true"); ap.add_argument("--check", action="store_true"); ap.add_argument("--resum", action="store_true")
    ap.add_argument("--models", nargs="*", default=None); ap.add_argument("--nomes-cap-al-catala", action="store_true")
    ap.add_argument("--n-samples", default=None)
    ap.add_argument("--prova", action="store_true", help="prova curta: Qwen4, 8 frases per direcció, fitxer de sortida a part")
    a = ap.parse_args()
    if a.prova:
        global PROVA
        PROVA = True; a.models = a.models or ["qwen4-35b"]; a.n_samples = a.n_samples or "8"
        c.OUTDIR = os.path.expanduser("~/resultats/flores_20261208_prova")
    if a.pedac: return pedac()
    if a.resum: return resum()
    E = entrades()
    tria = a.models or BLOC1
    dolents = [n for n in tria if n not in E]
    if dolents: sys.exit("Models desconeguts: " + ", ".join(dolents) + " | disponibles: " + ", ".join(E))
    tasques = CAP if a.nomes_cap_al_catala else CAP + DES
    if a.check:
        ok = MARCA in open(MODEL_PY, encoding="utf-8").read()
        print(("OK   " if ok else "FALTA") + " pedaç a model.py")
        for n in tria:
            m = E[n]; p = m.get("path") or c.find_gguf(m["pattern"]); hi = bool(p) and os.path.exists(p); ok = ok and hi
            fet = os.path.exists(os.path.join(c.HARNESS, m["reg"]["output"]))
            print(("OK   " if hi else "FALTA") + f" {n}: {p}" + ("   [JA TÉ RESULTATS: el harness el saltarà]" if fet else ""))
        for d in ("models--Unbabel--wmt22-comet-da", "models--xlm-roberta-large", "datasets--facebook--flores"):
            hi = bool(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/" + d)) or glob.glob("/dades/models/hf/hub/" + d)); ok = ok and hi
            print(("OK   " if hi else "FALTA") + " " + d)
        viu = subprocess.run(["pgrep", "-fa", "bin/llama-server -m"], capture_output=True, text=True).stdout.strip()
        print("servidors vius: " + (viu or "cap"))
        print(f"{len(tria)} models x {len(tasques)} direccions x {a.n_samples or 400} frases = {len(tria)*len(tasques)*int(a.n_samples or 400)} traduccions")
        print("direccions: " + ", ".join(t.replace("catalan_bench_flores_", "") for t in tasques))
        sys.exit(0 if ok and not viu else 1)
    if MARCA not in open(MODEL_PY, encoding="utf-8").read(): sys.exit("Falta el pedaç: executa primer --pedac.")
    os.makedirs(c.OUTDIR, exist_ok=True)
    os.environ["FLORES_TASKS"] = ",".join(tasques)
    c.EXTRA_ARGS = ["--benchmarks", "flores"] + (["--n-samples", str(a.n_samples)] if a.n_samples else [])
    if PROVA:                                       # la prova ha de deixar registrades també les entrades de la tanda
        PROVA_E = E; globals()["PROVA"] = False; c.MODELS = c.MODELS + list(entrades().values()) + list(PROVA_E.values()); globals()["PROVA"] = True
    else:
        c.MODELS = c.MODELS + list(E.values())      # el registre conserva les entrades del CLAM i hi afegeix les noves
    c.log("=== TANDA FLORES AMPLIAT v1 === direccions: " + os.environ["FLORES_TASKS"].replace("catalan_bench_flores_", ""))
    c.register_models()
    res = {n: c.run_model(E[n]) for n in tria}
    c.log("=== FI === bé: " + (", ".join(k for k, v in res.items() if v) or "cap") + " | incidències: " + (", ".join(k for k, v in res.items() if not v) or "cap"))
    resum()

if __name__ == "__main__":
    main()
