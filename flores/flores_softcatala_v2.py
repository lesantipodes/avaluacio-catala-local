#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FLORES AMB ELS TRADUCTORS DE SOFTCATALÀ — v2, 11/12/2026
v2: --check accepta el vocabulari en .txt o en .json (sis dels deu models el porten en .json). La resta és idèntica a la v1.
Línia de base per a les tandes FLORES del 08-11/12: els models de traducció que Softcatalà té en producció
(OpenNMT, inferència amb CTranslate2), sobre les mateixes 400 frases de devtest i amb el mateix COMET
(Unbabel/wmt22-comet-da, CPU, batch 8) que flores_trad_v3.py.
No hi ha model de portuguès: es mesuren 10 direccions (de, fr, it, en, es; cap al català i des del català).

Tres passos, en dos entorns (CTranslate2 és una pila de dependències diferent de la del harness):
  1. cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_softcatala_v2.py --exporta    frases de FLORES -> font.json
  2. /dades/eines/venv-ctranslate2/bin/python ~/guions/flores_softcatala_v2.py --tradueix     traduccions -> <dir>.jsonl
  3. cd ~/ai-eval-catalan/llm && uv run python ~/guions/flores_softcatala_v2.py --puntua      COMET -> resultats.json
  qualsevol python:  ~/guions/flores_softcatala_v2.py --resum     i     --check
Cada pas salta el que ja està fet. No sobreescriu traduccions completes. No engega cap servidor ni fa servir la GPU.
Resultats a ~/resultats/flores_softcatala_20261211/.
"""
import argparse, json, os, sys, time
OUT = os.path.expanduser("~/resultats/flores_softcatala_20261211")
MODELS = "/dades/models/hf/manual"
N = 400
CAMP = {"ca": "sentence_cat_Latn", "de": "sentence_deu_Latn", "fr": "sentence_fra_Latn", "it": "sentence_ita_Latn", "en": "sentence_eng_Latn", "es": "sentence_spa_Latn"}
ISO3 = {"ca": "cat", "de": "deu", "fr": "fra", "it": "ita", "en": "eng", "es": "spa"}
ALTRES = ["de", "fr", "it", "en", "es"]
DIRS = [f"{l}-ca" for l in ALTRES] + [f"ca-{l}" for l in ALTRES]
def carpeta(d):
    s, t = d.split("-"); return os.path.join(MODELS, f"softcatala--translate-{ISO3[s]}-{ISO3[t]}")
def log(m):
    l = time.strftime("[%d/%m %H:%M:%S] ") + m; print(l, flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "run.log"), "a", encoding="utf-8") as f: f.write(l + "\n")
def linies(p): return sum(1 for _ in open(p, encoding="utf-8")) if os.path.exists(p) else 0
def sospitosa(src, mt):
    m = mt.rstrip(); return (len(m) < 0.45 * len(src)) or m.endswith((":", "**"))
def carrega_res():
    p = os.path.join(OUT, "resultats.json"); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}

def exporta():
    p = os.path.join(OUT, "font.json")
    if os.path.exists(p): return log("font.json ja existeix: no el toco")
    from datasets import load_dataset
    ds = load_dataset("facebook/flores", "all", split="devtest", trust_remote_code=True).select(range(N))
    F = {l: [r[c] for r in ds] for l, c in CAMP.items()}
    os.makedirs(OUT, exist_ok=True); json.dump(F, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"font.json: {N} frases de devtest en {len(F)} llengües · primera en català: «{F['ca'][0][:80]}»")

def tradueix():
    import ctranslate2
    F = json.load(open(os.path.join(OUT, "font.json"), encoding="utf-8"))
    log(f"=== TRADUCCIÓ AMB ELS MODELS DE SOFTCATALÀ === ctranslate2 {ctranslate2.__version__} · {len(DIRS)} direccions · {N} frases")
    for d in DIRS:
        s, t = d.split("-"); fo = os.path.join(OUT, d + ".jsonl"); md = carpeta(d)
        if linies(fo) == N: log(f"{d}: ja feta, la salto"); continue
        if os.path.exists(fo): log(f"ATENCIÓ {d}: {fo} existeix però és incomplet ({linies(fo)} línies); no el toco"); continue
        if not os.path.exists(os.path.join(md, "model.bin")): log(f"FALTA {d}: no trobo {md}/model.bin"); continue
        sp = os.path.join(md, "sp_m.model")
        try:      # la tokenització de la fitxa del model: pyonmttok, mode «none», amb el SentencePiece del model
            import pyonmttok
            tk = pyonmttok.Tokenizer(mode="none", sp_model_path=sp); via = "pyonmttok " + pyonmttok.__version__
            tok = lambda x: tk.tokenize(x)[0]; detok = lambda ts: tk.detokenize(ts)
        except Exception as e:      # si pyonmttok no es pot instal·lar: el mateix SentencePiece, directament
            import sentencepiece as spm
            m = spm.SentencePieceProcessor(model_file=sp); via = f"sentencepiece (pyonmttok no disponible: {str(e)[:60]})"
            tok = lambda x: m.encode(x, out_type=str); detok = lambda ts: m.decode_pieces(ts)
        tr = ctranslate2.Translator(md, device="cpu", inter_threads=1, intra_threads=16)
        t0 = time.time(); src = F[s]
        res = tr.translate_batch([tok(x) for x in src], max_batch_size=32)
        mts = [detok(r.hypotheses[0]).strip() for r in res]
        with open(fo, "w", encoding="utf-8") as f:
            for x, ref, mt in zip(src, F[t], mts): f.write(json.dumps({"src": x, "ref": ref, "mt": mt}, ensure_ascii=False) + "\n")
        log(f"{d}: {N} frases en {time.time()-t0:.1f} s · {via} · buides: {sum(1 for m_ in mts if not m_)} · sospitoses: {sum(1 for x, m_ in zip(src, mts) if sospitosa(x, m_))} · exemple: «{mts[0][:90]}»")
    log("=== FI DE LA TRADUCCIÓ ===")

def puntua():
    R = carrega_res(); pend = [d for d in DIRS if linies(os.path.join(OUT, d + ".jsonl")) == N and d not in R]
    if not pend: return log("res per puntuar")
    from comet import download_model, load_from_checkpoint
    cm = load_from_checkpoint(download_model("Unbabel/wmt22-comet-da"))
    for d in pend:
        ex = [json.loads(l) for l in open(os.path.join(OUT, d + ".jsonl"), encoding="utf-8")]
        for e in ex:
            if not e["mt"]: e["mt"] = " "
        t1 = time.time(); sc = float(cm.predict(ex, batch_size=8, gpus=0).system_score)
        R = carrega_res(); R[d] = {"comet": sc, "n": len(ex), "sospitoses": sum(1 for e in ex if sospitosa(e["src"], e["mt"]))}
        tmp = os.path.join(OUT, "resultats.json.tmp"); json.dump(R, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, os.path.join(OUT, "resultats.json"))
        log(f"{d}: COMET {sc:.4f} · {time.time()-t1:.0f} s")
    log("=== FI DE LA PUNTUACIÓ ===")

def resum():
    R = carrega_res()
    def fila(nom, D):
        v = lambda d: D.get(d, {}).get("comet")
        def mitj(ds):
            xs = [v(d) for d in ds]; return f"{sum(xs)/len(xs):.4f}" if all(x is not None for x in xs) else "     —"
        print(f"{nom:<16}" + " ".join(f"{v(d):.4f}" if v(d) is not None else "     —" for d in DIRS) + "  " + mitj(DIRS[:5]) + "  " + mitj(DIRS[5:]) + "  " + mitj(DIRS[:3]) + "  " + mitj(DIRS[5:8]))
    print(f"{'model':<16}" + " ".join(f"{d:>6}" for d in DIRS) + "    ->ca    ca->  ->ca(3)  ca->(3)")
    fila("softcatala", R)
    pt = os.path.expanduser("~/resultats/flores_trad_20261209/resultats.json")
    if os.path.exists(pt):
        T = json.load(open(pt, encoding="utf-8"))
        for n in ("salamandrata", "index35b", "translategemma", "index9b", "nailong9b", "eurollm"):
            if n in T: fila(n, T[n])
    print("->ca i ca->: mitjana de les cinc llengües (de, fr, it, en, es). (3): només de, fr, it, que són les que comparteix amb la tanda del harness.")

def check():
    ok = True
    for d in DIRS:
        md = carpeta(d); hi = all(os.path.exists(os.path.join(md, f)) for f in ("model.bin", "sp_m.model")) and any(os.path.exists(os.path.join(md, "shared_vocabulary." + e)) for e in ("txt", "json")); ok = ok and hi
        print(("OK   " if hi else "FALTA") + f" {d}: {md}")
    for mod in ("ctranslate2", "pyonmttok", "sentencepiece", "datasets", "comet"):
        try: __import__(mod); print(f"      {mod}: disponible en aquest entorn")
        except Exception: print(f"      {mod}: no és en aquest entorn")
    print("font.json: " + ("hi és" if os.path.exists(os.path.join(OUT, "font.json")) else "encara no"))
    print("traduccions completes: " + (", ".join(d for d in DIRS if linies(os.path.join(OUT, d + ".jsonl")) == N) or "cap"))
    print(f"{len(DIRS)} direccions x {N} frases = {len(DIRS)*N} traduccions, a la CPU")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for x in ("exporta", "tradueix", "puntua", "resum", "check"): ap.add_argument("--" + x, action="store_true")
    a = ap.parse_args()
    if a.check: check()
    elif a.exporta: exporta()
    elif a.tradueix: tradueix()
    elif a.puntua: puntua()
    else: resum()
