#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ACTUALITZACIÓ DEL HARNESS ai-eval-catalan I PEDAÇ (e): DESAR LES MOSTRES — v3, 13/12/2026
v3 (després d'actualitzar i validar, 11:26-11:38): (1) pas nou --mostres-v2: substitueix llm/mostres_felicia.py per una versió
que retalla el que sobra — de cada frase de FLORES lm-eval desa el registre sencer del conjunt de dades, amb les dues-centes
llengües (20 MB per a 800 mostres); la v2 en conserva només les de la direcció que es tradueix. La versió anterior es conserva
com a mostres_felicia.py.v1-20261213. (2) llamaserver.py entra a la llista de fitxers que el pedaç (e) toca, perquè una
actualització futura el conservi i --estat no en doni un avís fals.
v2: la v1 es va aturar a la Felícia (11:03) just després de fer la còpia en tar, perquè tar va tornar un codi diferent de zero,
i no va deixar escrit per què. Canvis: (1) la còpia que compta passa a ser una carpeta amb els tres fitxers modificats i el
diff dels pedaços (amb això i git es pot tornar enrere del tot); el tar de tot el harness es fa igualment, però si tar es
queixa s'anota el que diu i es continua, sempre que l'arxiu contingui llm/model.py; (2) les còpies porten l'hora al nom,
per no topar amb les d'un intent anterior. La resta és idèntica a la v1.

Dues feines, cadascuna en un pas, i un pas previ de lectura:

  python3 ~/guions/harness_actualitza.py --estat            NOMÉS LLEGEIX: versió instal·lada, fitxers tocats, pedaços presents
  python3 ~/guions/harness_actualitza.py --actualitza       posa el harness a la versió actual de Softcatalà i hi torna a aplicar els pedaços (a)-(d)
  python3 ~/guions/harness_actualitza.py --pedac-mostres    pedaç (e): el harness desa cada petició i cada resposta en un fitxer

Per què. La versió instal·lada (bc20ca1, 30/09/2026) treu de COMET les respostes buides de FLORES; Softcatalà ho va
corregir el 14/10/2026. I el harness només desa les notes: de les respostes del model no en queda res. Així la traducció
de l'Inkling 2 Mini va constar dues setmanes amb una nota calculada sobre una part de les frases (registre de la fase,
PROCÉS/20261211, B10). Norma de l'11/12/2026: tota prova ha de desar el que calgui per revisar-la.

--actualitza, pas a pas (s'atura al primer dubte i ho deixa tot com estava):
  1. comprova que no hi ha cap servidor ni sessió de tmux, que només estan tocats model.py, inference.py i models_config.py,
     i que el bloc de models de la Felícia és l'únic canvi de models_config.py (el regenera l'orquestrador a cada tanda);
  2. baixa la versió nova (git fetch) sense aplicar-la;
  3. còpia de tot el harness (sense l'entorn .venv) a ~/resultats/harness_abans_actualitzar_20261213.tar.gz
     i dels pedaços locals a ~/resultats/harness_pedacos_locals_20261213.diff;
  4. ASSAIG en una còpia de treball a part: aplica-hi els pedaços locals sobre la versió nova; si no encaixen, no toca res;
  5. aplica-ho de debò (git merge --ff-only) i torna a posar-hi els pedaços;
  6. comprova que els quatre pedaços hi són, que la correcció de Softcatalà hi és i que els fitxers són Python vàlid.
  Si el pas 5 o el 6 fallen, torna a la versió anterior amb els pedaços posats.

--pedac-mostres: afegeix llm/mostres_felicia.py i quatre línies a llamaserver.py i model.py (còpies .pre-mostres-20261213).
  Si la variable d'entorn MOSTRES_FITXER existeix, cada petició directa (STS, CatCoLA, CLUB, CaSum) s'hi escriu sencera, amb la
  resposta sencera del servidor (text, traça de raonament, motiu de final, tokens), i les proves que passen per lm-eval
  (FLORES, IFEval, Mantinc) hi escriuen les seves mostres. Sense la variable, el harness es comporta exactament com abans.
  Cap error en desar pot aturar una tanda: s'avisa i es continua. La variable la posa clam_run_v10.py.
"""
import argparse, ast, os, subprocess, sys, tempfile, time

ARREL = os.path.expanduser(os.environ.get("HA_ARREL", "~/ai-eval-catalan"))
RES = os.path.expanduser(os.environ.get("HA_RESULTATS", "~/resultats"))
LLM = os.path.join(ARREL, "llm")
VELLA = "bc20ca1"
MARKER = "# --- MODELS DE LA FELÍCIA (afegits per clam_run.py"
TOCABLES = {"llm/model.py", "llm/inference.py", "llm/models_config.py", "llm/llamaserver.py"}
PEDACOS = [("a", "llm/inference.py", '"gpt-oss" in model_name'), ("b", "llm/inference.py", '"inkling" in model_name'),
           ("c", "llm/model.py", "CLUB QA: resposta buida"), ("d", "llm/model.py", "# FLORES AMPLIAT (Felícia, 08/12/2026)")]
PEDAC_E = [("e", "llm/model.py", "pedaç (e) Felícia, 13/12/2026"), ("e", "llm/llamaserver.py", "pedaç (e) Felícia, 13/12/2026")]
CORRECCIO = "A logged empty response is a model failure that must still be scored"
MARCA_E = "pedaç (e) Felícia, 13/12/2026"
SEG = os.path.join(RES, "harness_abans_actualitzar_" + time.strftime("%Y%m%d_%H%M"))     # carpeta de còpies d'aquest intent
TAR = os.path.join(SEG, "harness_sencer.tar.gz")
DIFF = os.path.join(SEG, "pedacos_locals.diff")
LOG = os.path.join(RES, "harness_actualitzacio_20261213.log")

def log(m):
    l = time.strftime("[%d/%m %H:%M:%S] ") + m; print(l, flush=True)
    os.makedirs(RES, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(l + "\n")
def git(*a, check=True, cwd=None):
    r = subprocess.run(["git"] + list(a), cwd=cwd or ARREL, capture_output=True, text=True)
    if check and r.returncode != 0: raise RuntimeError(f"git {' '.join(a)}: {(r.stderr or r.stdout).strip()[:300]}")
    return r
def llegeix(rel): return open(os.path.join(ARREL, rel), encoding="utf-8").read()
def escriu(rel, s): open(os.path.join(ARREL, rel), "w", encoding="utf-8").write(s)
def cap(): return git("rev-parse", "--short=7", "HEAD").stdout.strip()
def tocats(): return sorted(l[3:] for l in git("status", "--porcelain", "--untracked-files=no").stdout.splitlines() if l.strip())
def vius():
    s = subprocess.run(["pgrep", "-fa", "bin/llama-server -m"], capture_output=True, text=True).stdout.strip()
    t = subprocess.run(["tmux", "ls"], capture_output=True, text=True).stdout.strip() if subprocess.run(["which", "tmux"], capture_output=True).returncode == 0 else ""
    return s, t
def sense_bloc(src): return (src[:src.index(MARKER)].rstrip() + "\n") if MARKER in src else src
def valid(rel):
    try: ast.parse(llegeix(rel)); return True
    except SyntaxError as e: log(f"ERROR de sintaxi a {rel}: {e}"); return False
def pedacos_presents():
    return {p: (m in llegeix(rel)) for p, rel, m in PEDACOS}

def estat():
    print(f"harness: {ARREL}")
    print(f"versió instal·lada: {cap()}  ({git('log', '-1', '--format=%ad %s', '--date=short').stdout.strip()[:90]})")
    print(f"origen: {git('remote', 'get-url', 'origin', check=False).stdout.strip()} · branca: {git('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()}")
    t = tocats(); print("fitxers seguits per git i modificats: " + (", ".join(t) or "cap"))
    for x in t:
        if x not in TOCABLES: print(f"  ATENCIÓ: {x} no és dels tres esperats")
    for p, ok in pedacos_presents().items(): print(("OK   " if ok else "FALTA") + f" pedaç ({p})")
    print(("OK   " if CORRECCIO in llegeix("llm/model.py") else "NO   ") + " correcció de Softcatalà de les respostes buides (14/10/2026)")
    te = os.path.exists(os.path.join(LLM, "mostres_felicia.py")) and MARCA_E in llegeix("llm/model.py")
    print(("OK   " if te else "NO   ") + " pedaç (e): desar les mostres" + ((" · mostres_felicia.py versió " + ("2" if "VERSIO = 2" in llegeix("llm/mostres_felicia.py") else "1")) if te else ""))
    mc = llegeix("llm/models_config.py"); cmp_ = git("show", "HEAD:llm/models_config.py").stdout
    print("models_config.py sense el bloc de la Felícia és igual que l'original: " + ("sí" if sense_bloc(mc).rstrip() == cmp_.rstrip() else "NO"))
    nt = git("status", "--porcelain").stdout.count("\n??")
    print(f"fitxers no seguits per git (resultats, còpies): {nt}")
    s, tm = vius(); print("servidors vius: " + (s or "cap")); print("sessions de tmux: " + (tm or "cap"))
    cp = sorted(x for x in os.listdir(RES) if x.startswith("harness_abans_actualitzar_")) if os.path.isdir(RES) else []
    print("còpies prèvies a " + RES + ": " + (", ".join(cp) or "cap"))

def actualitza():
    s, tm = vius()
    if s or tm: sys.exit("Hi ha un servidor o una sessió de tmux vius: no faig res.\n" + s + "\n" + tm)
    vell = cap(); t = tocats()
    if any(x not in TOCABLES for x in t): sys.exit("Hi ha fitxers modificats que no esperava: " + ", ".join(x for x in t if x not in TOCABLES) + ". No faig res.")
    if CORRECCIO in llegeix("llm/model.py"): sys.exit(f"El harness ja té la correcció de Softcatalà (versió {vell}): no hi ha res a actualitzar.")
    falten = [p for p, ok in pedacos_presents().items() if not ok]
    if falten: sys.exit("Falten pedaços locals abans de començar: " + ", ".join(falten) + ". No faig res.")
    te_e = os.path.exists(os.path.join(LLM, "mostres_felicia.py"))
    mc_orig = llegeix("llm/models_config.py")
    if sense_bloc(mc_orig).rstrip() != git("show", "HEAD:llm/models_config.py").stdout.rstrip():
        sys.exit("models_config.py té canvis que no són el bloc de la Felícia: no faig res.")
    if os.path.exists(SEG): sys.exit(f"Ja existeix {SEG}: torna-ho a provar d'aquí a un minut.")
    log(f"=== ACTUALITZACIÓ DEL HARNESS === versió instal·lada: {vell}")
    git("fetch", "origin")
    branca = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    desti = "origin/" + branca if git("rev-parse", "--verify", "-q", "origin/" + branca, check=False).returncode == 0 else "origin/main"
    nou = git("rev-parse", "--short=7", desti).stdout.strip()
    if nou == vell: sys.exit("No hi ha cap versió més nova a l'origen.")
    if git("merge-base", "--is-ancestor", "HEAD", desti, check=False).returncode != 0: sys.exit(f"{desti} no continua la versió instal·lada: no faig res.")
    log(f"versió nova: {nou} ({desti}) · canvis a llm/ des de {vell}:")
    for l in git("diff", "--stat", f"HEAD..{desti}", "--", "llm/model.py", "llm/inference.py", "llm/models_config.py", "llm/llamaserver.py", "llm/run_evals.py", "llm/pyproject.toml", "llm/uv.lock").stdout.strip().splitlines(): log("   " + l)
    dep = git("diff", "--stat", f"HEAD..{desti}", "--", "llm/pyproject.toml", "llm/uv.lock").stdout.strip()
    if dep: log("ATENCIÓ: canvien les dependències; després caldrà «uv sync» a llm/")
    # 3. còpies
    os.makedirs(SEG)
    d = git("diff", "HEAD", "--", "llm/model.py", "llm/inference.py", "llm/llamaserver.py").stdout
    open(DIFF, "w", encoding="utf-8").write(d)
    for rel in ("llm/model.py", "llm/inference.py", "llm/models_config.py", "llm/llamaserver.py"):
        open(os.path.join(SEG, os.path.basename(rel)), "w", encoding="utf-8").write(llegeix(rel))
    if not d.strip() or open(os.path.join(SEG, "model.py"), encoding="utf-8").read() != llegeix("llm/model.py"): sys.exit("La còpia dels fitxers modificats no ha quedat bé: no faig res.")
    log(f"còpia essencial: {SEG} (quatre fitxers i els pedaços locals, {d.count(chr(10))} línies de diff)")
    r = subprocess.run(["tar", "czf", TAR, "--exclude=.venv", "-C", os.path.dirname(ARREL), os.path.basename(ARREL)], capture_output=True, text=True)
    dins = subprocess.run(["tar", "tzf", TAR], capture_output=True, text=True).stdout if os.path.exists(TAR) else ""
    if r.returncode != 0: log(f"AVÍS: tar ha tornat el codi {r.returncode}: " + " | ".join((r.stderr or "").strip().splitlines()[:6])[:500])
    if os.path.basename(ARREL) + "/llm/model.py" in dins: log(f"còpia sencera: {TAR} ({os.path.getsize(TAR)/2**20:.1f} MiB, {dins.count(chr(10))} fitxers)")
    else: log("AVÍS: la còpia sencera en tar no és utilitzable; continuo amb la còpia essencial i git")
    # 4. assaig
    tmp = tempfile.mkdtemp(prefix="harness_assaig_")
    try:
        git("worktree", "add", "--detach", "-q", tmp, desti)
        a = git("apply", "--check", DIFF, check=False, cwd=tmp)
        if a.returncode != 0:
            log("ASSAIG FALLAT: els pedaços locals no encaixen sobre la versió nova. No he tocat res.\n" + a.stderr[:600]); sys.exit(1)
        log("assaig: els pedaços locals encaixen sobre la versió nova")
    finally:
        git("worktree", "remove", "--force", tmp, check=False)
    # 5. de debò
    def restaura(motiu):
        log(f"ERROR: {motiu}. Torno a la versió {vell} amb els pedaços posats.")
        git("checkout", "--", "llm/model.py", "llm/inference.py", "llm/models_config.py", "llm/llamaserver.py", check=False)
        git("reset", "-q", "--hard", vell)
        git("apply", DIFF); escriu("llm/models_config.py", mc_orig)
        log("restaurat: " + cap() + " · pedaços: " + str(pedacos_presents())); sys.exit(1)
    git("checkout", "--", "llm/model.py", "llm/inference.py", "llm/models_config.py", "llm/llamaserver.py")
    m = git("merge", "--ff-only", "-q", desti, check=False)
    if m.returncode != 0: restaura("git merge --ff-only ha fallat: " + (m.stderr or m.stdout).strip()[:300])
    a = git("apply", DIFF, check=False)
    if a.returncode != 0: restaura("els pedaços no s'han pogut aplicar: " + a.stderr[:300])
    # 6. comprovacions
    pp = pedacos_presents()
    if not all(pp.values()): restaura("després d'aplicar falten pedaços: " + str(pp))
    if CORRECCIO not in llegeix("llm/model.py"): restaura("la versió nova no porta la correcció de les respostes buides")
    if not (valid("llm/model.py") and valid("llm/inference.py") and valid("llm/llamaserver.py")): restaura("un fitxer no és Python vàlid")
    if te_e and not all(m in llegeix(rel) for _, rel, m in PEDAC_E): restaura("després d'aplicar falta el pedaç (e)")
    log(f"FET: harness a la versió {cap()} amb els pedaços (a), (b), (c) i (d) i la correcció de Softcatalà.")
    log("El bloc de models de la Felícia a models_config.py l'escriurà l'orquestrador a la pròxima tanda.")
    log(f"Per desfer-ho: cd {ARREL} && git checkout -- llm && git reset --hard {vell} && git apply {DIFF} && cp {SEG}/models_config.py llm/")

MOSTRES_PY = '''# -*- coding: utf-8 -*-
\"\"\"Desa les peticions i les respostes del harness en un fitxer JSONL (''' + MARCA_E + '''; versió 2).
Només actua si existeix la variable d'entorn MOSTRES_FITXER. Mai no llança cap excepció: si no pot desar, avisa i continua.
v2: de cada mostra de FLORES es conserven només les frases de les dues llengües de la direcció (lm-eval hi posa les dues-centes).\"\"\"
import json, os, sys, time

VERSIO = 2
_ISO = {"ca": "cat", "en": "eng", "es": "spa", "de": "deu", "fr": "fra", "it": "ita", "pt": "por", "gl": "glg", "eu": "eus"}


def _fitxer():
    return os.environ.get("MOSTRES_FITXER")


def _desa(reg):
    f = _fitxer()
    if not f:
        return
    try:
        d = os.path.dirname(f)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(f, "a", encoding="utf-8") as h:
            h.write(json.dumps(reg, ensure_ascii=False, default=str) + "\\n")
    except Exception as e:  # una mostra no desada no ha d'aturar mai una tanda
        print(f"    [avís] mostres: no s'ha pogut desar ({e})", flush=True)


def _prova():
    \"\"\"Nom de la funció run_* del harness que ha fet la petició (run_sts_ca, run_catcola, run_club_qa, run_casum...).\"\"\"
    try:
        fr = sys._getframe(2)
        while fr is not None:
            if fr.f_code.co_name.startswith("run_"):
                return fr.f_code.co_name
            fr = fr.f_back
    except Exception:
        pass
    return "?"


def directa(cami, peticio, resposta):
    \"\"\"Una petició directa al servidor: la petició sencera i la resposta sencera (text, traça, motiu de final, tokens).\"\"\"
    if not _fitxer():
        return
    _desa({"via": "directa", "prova": _prova(), "hora": time.strftime("%Y-%m-%d %H:%M:%S"), "cami": cami,
           "peticio": peticio, "resposta": resposta})


def _textos(x, acc):
    if isinstance(x, str):
        acc.append(x)
        if x[:1] in "[{":  # lm-eval hi posa els missatges del xat com a text JSON, amb els accents escapats
            try:
                _textos(json.loads(x), acc)
            except Exception:
                pass
    elif isinstance(x, dict):
        for v in x.values():
            _textos(v, acc)
    elif isinstance(x, (list, tuple)):
        for v in x:
            _textos(v, acc)


def retalla(tasca, m):
    \"\"\"Treu d'una mostra de lm-eval les frases de FLORES de les llengües que no intervenen en la traducció.
    Conserva les dues de la direcció (pel nom de la tasca) i qualsevol altra que aparegui a la instrucció o a la referència.
    Si no en pot identificar cap, no retalla res.\"\"\"
    try:
        doc = m.get("doc") if isinstance(m, dict) else None
        if not isinstance(doc, dict):
            return m
        camps = [k for k in doc if k.startswith("sentence_")]
        if len(camps) <= 4:
            return m
        guarda = set()
        d = str(tasca).rsplit("_", 1)[-1].split("-")
        if len(d) == 2:
            for x in d:
                for k in camps:
                    if k.startswith("sentence_" + _ISO.get(x, "???") + "_"):
                        guarda.add(k)
        usats = []
        _textos(m.get("arguments"), usats)
        _textos(m.get("target"), usats)
        for k in camps:
            v = doc[k]
            if isinstance(v, str) and len(v) > 8 and any(v in u for u in usats):
                guarda.add(k)
        if not guarda:
            return m
        nou = {k: v for k, v in doc.items() if not k.startswith("sentence_") or k in guarda}
        nou["_frases_d_altres_llengues_tretes"] = len(camps) - len(guarda)
        m = dict(m)
        m["doc"] = nou
    except Exception:
        pass
    return m


def lm_eval(results):
    \"\"\"Les mostres que retorna lm-eval (FLORES, IFEval, Mantinc): document, instrucció, resposta crua i filtrada.\"\"\"
    if not _fitxer():
        return
    try:
        for tasca, mostres in ((results or {}).get("samples") or {}).items():
            for m in mostres:
                _desa({"via": "lm-eval", "prova": tasca, "hora": time.strftime("%Y-%m-%d %H:%M:%S"), "mostra": retalla(tasca, m)})
    except Exception as e:
        print(f"    [avís] mostres: no s'han pogut desar les de lm-eval ({e})", flush=True)
'''

def pedac_mostres():
    s, tm = vius()
    if s or tm: sys.exit("Hi ha un servidor o una sessió de tmux vius: no faig res.")
    if CORRECCIO not in llegeix("llm/model.py"): sys.exit("Primer cal --actualitza: aquest pedaç està escrit per a la versió nova del harness.")
    mp, lp = llegeix("llm/model.py"), llegeix("llm/llamaserver.py")
    if MARCA_E in mp or MARCA_E in lp or os.path.exists(os.path.join(LLM, "mostres_felicia.py")): sys.exit("El pedaç (e) ja hi és: no faig res.")
    copies = [os.path.join(LLM, f + ".pre-mostres-20261213") for f in ("model.py", "llamaserver.py")]
    for c in copies:
        if os.path.exists(c): sys.exit(f"Ja existeix {c}: no la sobreescric ni toco res.")
    E = "  # " + MARCA_E
    def canvia(src, vell, nou, nom):
        if src.count(vell) != 1: sys.exit(f"No reconec {nom}: l'àncora «{vell.strip()[:50]}» hi surt {src.count(vell)} vegades. No toco res.")
        return src.replace(vell, nou)
    lp2 = canvia(lp, "import json\nimport urllib.request\n", "import json\nimport urllib.request\n\nimport mostres_felicia" + E + "\n", "llamaserver.py")
    lp2 = canvia(lp2, '        return call_with_retries(\n            _request,\n            f"llama-server request to {path}",\n            retries=self.max_retries,\n        )\n',
                 '        _resposta = call_with_retries(\n            _request,\n            f"llama-server request to {path}",\n            retries=self.max_retries,\n        )\n'
                 '        mostres_felicia.directa(path, payload_data, _resposta)' + E + '\n        return _resposta\n', "llamaserver.py")
    mp2 = canvia(mp, "from llamaserver import LlamaServerModel\n", "from llamaserver import LlamaServerModel\nimport mostres_felicia" + E + "\n", "model.py")
    mp2 = canvia(mp2, "    comet_model = _load_comet_model()\n    return _score_flores_comet(results, flores_tasks, comet_model)\n",
                 "    mostres_felicia.lm_eval(results)" + E + "\n    comet_model = _load_comet_model()\n    return _score_flores_comet(results, flores_tasks, comet_model)\n", "model.py")
    mp2 = canvia(mp2, "            log_samples=False,\n", '            log_samples=bool(os.environ.get("MOSTRES_FITXER")),' + E + "\n", "model.py")
    mp2 = canvia(mp2, '    score = results["results"].get(task_name, {})\n', "    mostres_felicia.lm_eval(results)" + E + '\n    score = results["results"].get(task_name, {})\n', "model.py")
    for nom, src in (("model.py", mp2), ("llamaserver.py", lp2), ("mostres_felicia.py", MOSTRES_PY)):
        try: ast.parse(src)
        except SyntaxError as e: sys.exit(f"{nom} no seria Python vàlid ({e}): no toco res.")
    open(copies[0], "w", encoding="utf-8").write(mp); open(copies[1], "w", encoding="utf-8").write(lp)
    escriu("llm/mostres_felicia.py", MOSTRES_PY); escriu("llm/llamaserver.py", lp2); escriu("llm/model.py", mp2)
    log("=== PEDAÇ (e) APLICAT === llm/mostres_felicia.py (nou) · llamaserver.py (2 canvis) · model.py (4 canvis) · còpies .pre-mostres-20261213")
    for rel in ("llm/llamaserver.py", "llm/model.py"):
        print(f"--- {rel}:"); print(git("diff", "--no-index", "--", os.path.join(ARREL, rel + ".pre-mostres-20261213"), os.path.join(ARREL, rel), check=False).stdout[-1800:] if rel.endswith("llamaserver.py") else "\n".join(l for l in llegeix(rel).split("\n") if MARCA_E in l))
    pp = pedacos_presents(); print("pedaços (a)-(d) encara presents: " + str(pp))

def mostres_v2():
    s, tm = vius()
    if s or tm: sys.exit("Hi ha un servidor o una sessió de tmux vius: no faig res.")
    f = os.path.join(LLM, "mostres_felicia.py"); c = f + ".v1-20261213"
    if not os.path.exists(f): sys.exit("No hi ha el pedaç (e): primer --pedac-mostres.")
    vell = open(f, encoding="utf-8").read()
    if "VERSIO = 2" in vell: sys.exit("mostres_felicia.py ja és la versió 2: no faig res.")
    if os.path.exists(c): sys.exit(f"Ja existeix {c}: no la sobreescric ni toco res.")
    try: ast.parse(MOSTRES_PY)
    except SyntaxError as e: sys.exit(f"La versió 2 no és Python vàlid ({e}): no toco res.")
    open(c, "w", encoding="utf-8").write(vell); open(f, "w", encoding="utf-8").write(MOSTRES_PY)
    log(f"=== mostres_felicia.py PASSAT A LA VERSIÓ 2 === (retalla les llengües de FLORES que no intervenen) · anterior a {c}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for x in ("estat", "actualitza", "pedac-mostres", "mostres-v2"): ap.add_argument("--" + x, action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(os.path.join(ARREL, ".git")): sys.exit(f"No trobo el repositori del harness a {ARREL}")
    if a.estat: estat()
    elif a.actualitza: actualitza()
    elif a.pedac_mostres: pedac_mostres()
    elif a.mostres_v2: mostres_v2()
    else: print(__doc__)
