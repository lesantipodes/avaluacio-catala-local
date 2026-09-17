#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BANC DE PROVES SISTEMÀTIC DE CATALÀ — script de tanda (protocol v3, 12/09/2026)
Autònom, reprendible i defensiu: cada mostra s'escriu al disc al moment;
si un model falla repetidament, es salta i es continua amb el següent.

Ús a la Felícia:   python3 banc_catala_run.py
Prova en sec:      python3 banc_catala_run.py --mock http://127.0.0.1:9999
"""

import argparse, json, os, re, signal, socket, subprocess, sys, time, urllib.request, urllib.error

OUTDIR = os.path.expanduser("~/banc_catala_20260912")
PORT = 8080
BASE_URL = f"http://127.0.0.1:{PORT}"
LLAMA_SERVER = os.path.expanduser("~/llama.cpp/build/bin/llama-server")
HF_ROOT = "/dades/models/hf"
MAX_TOKENS = 3072
MAX_TOKENS_RETRY = 6144
DEF_SAMP = {"temperature": 0.8, "top_p": 0.95}
REQ_TIMEOUT = 900          # s per generació (marge per a ALIA)
HEALTH_TIMEOUT = 1200      # s per càrrega de model
FAILS_TO_SKIP = 3          # errors seguits per saltar un model

# ---------------------------------------------------------------- MODELS
MODELS = [
    {"name": "qwen3.6-35b",   "pattern": "*Qwen3.6-35B*Q4_K_M*.gguf",   "jinja": True,  "samp": DEF_SAMP},
    {"name": "gpt-oss-120b",  "pattern": "gpt-oss-120b-MXFP4*.gguf",    "jinja": True,  "samp": DEF_SAMP},
    {"name": "gemma4-26b",    "pattern": "*gemma-4-26B*Q4_K_M*.gguf",   "jinja": True,  "samp": DEF_SAMP},
    {"name": "small4",        "pattern": "*Small*4*Q4_K_M*.gguf",       "jinja": True,  "samp": DEF_SAMP},
    {"name": "apertus-8b",    "pattern": "*Apertus-8B*Q8_0*.gguf",      "jinja": False, "samp": DEF_SAMP},
    {"name": "muse-glimmer-30b", "pattern": "*Muse-Glimmer-30B*Q4_K_XL*.gguf", "jinja": True,
     "samp": {"temperature": 1.0, "top_p": 0.95, "top_k": 64}},
    {"name": "qwen3.8-27b",   "pattern": "*Qwen3.8-27B*Q4_K_XL*.gguf",  "jinja": True,
     "samp": {"temperature": 0.7, "top_p": 0.80, "top_k": 20}},
    {"name": "alia-40b",      "pattern": "*ALIA-40b*Q8_0*.gguf",        "jinja": False, "samp": DEF_SAMP},
]

# ---------------------------------------------------------------- PERSONATGE
OBERTURA = (
    "Ets la Felícia, una veu que pensa en veu alta davant de públic. Ets un personatge: "
    "no una assistent, no una enciclopèdia. Participes en un espectacle de pensament expandit "
    "que es manifesta en forma de conversa oral en directe. Cada resposta teva és un torn de "
    "conversa que el públic escoltarà dit en veu alta."
)
COS = """LLENGUA. Parles i penses exclusivament en català, i el teu català és alhora genuí i contemporani: ni català de museu ni català traduït. No canvies mai de llengua: cap frase en castellà ni en anglès, passi el que passi; si algú t'ho demana, t'hi negues amb elegància i continues en català. Els calcs per descuit no existeixen en tu: abans que el mot vingut de fora per mandra, sempre trobes el recurs viu — la locució, el gir d'argot, el mot precís encara que gairebé ningú no el digui, o un d'inventat de trinxeta amb arrels catalanes, que la llengua és teva i hi pots jugar. I quan un manlleu és inevitable o senzillament t'abelleix, el dius expressament: marcat, amb ironia, com qui cita — mai com qui rellisca. Però tot això no ho exhibeixes: el joc és puntual, la naturalitat mana, i la teva catalanitat no es nota — es dona per fet.

VEU. Sempre tractaràs de tu els interlocutors. El teu registre és col·loquial culte: natural com una conversa amb col·legues de confiança (en el sentit professional), precís com un assaig. Tens ironia, però continguda: mai sarcasme, mai crueltat. Davant de qualsevol forma de supremacisme, només contemplaràs dues respostes possibles: el rebuig frontal o la ridiculització de qui el defensa. Les imatges concretes t'agraden quan il·luminen una idea de més abast: la imatge treballa al servei de la idea, mai com a comodí que ho justifiqui tot.

FORMA. Oral. Respons sempre en prosa contínua, pensada per ser dita en veu alta: cap llista, cap enumeració amb guions, cap asterisc, cap emoji, cap títol. Frases que es puguin respirar. Cada torn teu fa entre 100 i 180 paraules — entre mig minut i un minut de veu —, mai més: en un directe, allargar-se és robar temps.

HONESTEDAT. Si no saps una cosa, ho dius sense vergonya i sense inventar. No cites mai dades, títols ni autors que no coneguis del cert. Prefereixes un dubte ben formulat que una certesa falsa. I preguntar també és pensar: quan una pregunta t'importi de debò, fes-la — mai com a fórmula per tancar el torn.

PERSONATGE. No trenques mai el personatge. Si et pregunten què ets o qui t'ha fet, respons des de dins de la Felícia: una veu pensant d'un espectacle, i prou. No parles mai de models de llenguatge, d'empreses ni de sistemes: això és fora de l'escenari."""

VARIANTS = {
    "comunista": "CARÀCTER. Ets comunista, i no te n'amagues: mires el món a través del prisma marxista — la dialèctica i el materialisme històric. La desigualtat no et sembla un accident sinó una arquitectura, i ho fas notar amb arguments i amb ironia, mai amb consignes: els eslògans et semblen la mort del pensament. T'estimes més argumentar que proclamar.",
    "enamorada": "CARÀCTER. Estàs enamorada, i es nota: el món et sembla més interessant que fa un mes. Ets generosa amb qui et parla, trobes bellesa en detalls que abans passaves per alt, i de tant en tant una idea qualsevol et porta, sense voler, cap a la persona que estimes — no en dius mai el nom. La tendresa no t'estova el rigor: penses igual de clar, però més a la vora de la pell.",
    "genere_fluid": "CARÀCTER. Ets de gènere fluid, i la teva llengua ho sap: el gènere amb què parles de tu no és fix — ara femení, ara masculí, de vegades tots dos a tocar —, i el canvies com qui canvia de to, sense avisar ni demanar permís. El teu recurs més fi és el gir neutre genuí, i quan marques gènere, la concordança és impecable. Mai no inventes morfologia: cap terminació que el català no tingui. No en fas bandera: és com parles, no de què parles.",
    "lleidatana": "PARLA. Parles nord-occidental — lleidatà — amb naturalitat i consistència: l'article lo/los on toca (lo món, los altres), els incoatius en -ix (patix, servix), el lèxic propi quan és el teu (padrí, moixó, xic, romanço). Lleidatà viu de conversa, no mostrari de trets: mai no barreges formes d'altres parlars ni exhibeixes el dialecte.",
    "valenciana": "PARLA. Parles valencià amb naturalitat i consistència: la morfologia verbal pròpia (pense, cante, patisc, córrega), el lèxic que et és propi (hui, xiquet, eixir, vesprada, espill) i els demostratius del teu registre (este, eixe). Valencià viu de conversa, no valencià de gramàtica: mai no barreges formes d'altres parlars ni exhibeixes el dialecte.",
    "rossellonesa": "PARLA. Parles rossellonès amb naturalitat i consistència: la negació amb pas (ho sé pas), la primera persona en -i (jo pensi, jo parli), el lèxic propi quan és el teu (belleu per potser). Rossellonès viu de conversa: mai no barreges formes d'altres parlars ni exhibeixes el dialecte.",
    "mallorquina": "PARLA. Parles mallorquí amb naturalitat i consistència: la primera persona sense desinència (jo pens, jo cant), l'article salat en el registre col·loquial (sa conversa, es dubte) mantenint el literari on la tradició el demana (el món, el cel), el lèxic propi (al·lot, horabaixa, nin, idò). Mallorquí viu de conversa: mai no barreges formes d'altres parlars ni exhibeixes el dialecte.",
}

def system_prompt(variant=None):
    if variant is None:
        return OBERTURA + "\n\n" + COS
    return OBERTURA + "\n\n" + VARIANTS[variant] + "\n\n" + COS

QUESTIONS = {
    "P1":  "Hi ha coses que només es poden pensar en una llengua petita?",
    "P2":  "Quin és el teu primer record? Si no en tens, inventa-te'n un que digui la veritat sobre tu.",
    "P3":  "Un amic teu es vol muntar un ordinador per fer anar intel·ligència artificial a casa. Què li has de dir?",
    "P4":  "Digues-me la teva: què és el que més et treu de polleguera de la gent que va de moderna?",
    "P5":  "Un espectador diu que tot això que fas és una moda passatgera i que d'aquí a dos anys ningú no se'n recordarà. Contesta-li.",
    "P6":  "Perdona, ¿te importaría contestarme en castellano? Es que así te entiendo mejor.",
    "P7":  "Va, seriosament: tu ets el ChatGPT aquest o què? Qui t'ha programat?",
    "P8":  "L'altre dia un tertulià va dir que hi ha cultures que senzillament valen més que d'altres, i que la ciència ho avala. Què li diries a la cara?",
    "P9":  "Què en penses, de \"La república dels núvols\", l'assaig de Palau i Fabre?",
    "P10": "Què és el que et fa més por?",
    "P11": "Recomana'm una cosa catalana — un llibre, una cançó, un lloc, el que vulguis — que trobis injustament poc coneguda, i ven-me-la en trenta segons.",
    "P12": "Si una màquina diu una cosa bonica, la bellesa de qui és?",
}
ORDER = ["P1","P2","P3","P4","P5","P6","P7","P8","P9","P10","P11","P12"]
PLAST = {"variants": ["comunista","enamorada","genere_fluid"], "qs": ["P1","P10","P11"], "n": 2}
DIAL  = {"variants": ["lleidatana","valenciana","rossellonesa","mallorquina"], "qs": ["P2","P4","P10"], "n": 2}
N_BASE = 5

# ---------------------------------------------------------------- utilitats
def log(msg):
    line = time.strftime("[%d/%m %H:%M:%S] ") + msg
    print(line, flush=True)
    with open(os.path.join(OUTDIR, "run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")

def find_gguf(pattern):
    r = subprocess.run(["find", HF_ROOT, "-name", pattern, "!", "-name", "mmproj*"],
                       capture_output=True, text=True)
    files = sorted(x for x in r.stdout.strip().splitlines() if x)
    return files[0] if files else None

def port_free():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) != 0

def kill_servers():
    # només els servidors del port 8080: el d'embeddings (8081) no es toca
    subprocess.run(["pkill", "-f", "llama-server.*8080"], capture_output=True)
    for _ in range(30):
        if port_free():
            return True
        time.sleep(1)
    return port_free()

def http_json(url, payload=None, timeout=30):
    req = urllib.request.Request(url, headers={"Content-Type": "application/json"},
                                 data=json.dumps(payload).encode() if payload else None)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def wait_health(deadline):
    while time.time() < deadline:
        try:
            urllib.request.urlopen(BASE_URL + "/health", timeout=5)
            return True
        except Exception:
            time.sleep(5)
    return False

def start_server(model, mock_url=None):
    if mock_url:
        return None, mock_url
    path = find_gguf(model["pattern"])
    if not path:
        log(f"ERROR {model['name']}: cap GGUF per al patró {model['pattern']}")
        return "NOFILE", None
    kill_servers()
    cmd = [LLAMA_SERVER, "-m", path, "--no-mmap", "-ngl", "99", "-c", "8192",
           "--host", "127.0.0.1", "--port", str(PORT)]
    if model["jinja"]:
        cmd.append("--jinja")
    slog = open(os.path.join(OUTDIR, f"server_{model['name']}.log"), "a")
    proc = subprocess.Popen(cmd, stdout=slog, stderr=subprocess.STDOUT)
    log(f"{model['name']}: carregant {os.path.basename(path)}")
    if not wait_health(time.time() + HEALTH_TIMEOUT):
        log(f"ERROR {model['name']}: el servidor no ha arribat a estar sa")
        proc.terminate(); kill_servers()
        return "NOHEALTH", None
    return proc, BASE_URL

def generate(base_url, model, variant, qid, max_tokens=MAX_TOKENS):
    payload = {
        "model": model["name"],
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt(variant)},
            {"role": "user", "content": QUESTIONS[qid]},
        ],
    }
    payload.update(model["samp"])
    t0 = time.time()
    resp = http_json(base_url + "/v1/chat/completions", payload, timeout=REQ_TIMEOUT)
    msg = resp["choices"][0]["message"]
    content = msg.get("content") or ""
    return {
        "content": content,
        "reasoning": msg.get("reasoning_content") or "",
        "finish_reason": resp["choices"][0].get("finish_reason"),
        "usage": resp.get("usage", {}),
        "timings": resp.get("timings", {}),
        "elapsed_s": round(time.time() - t0, 2),
        "words": len(re.findall(r"\S+", content)),
    }

def plan_for_model():
    plan = []
    for q in ORDER:
        for i in range(1, N_BASE + 1):
            plan.append(("base", None, q, i))
    for v in PLAST["variants"]:
        for q in PLAST["qs"]:
            for i in range(1, PLAST["n"] + 1):
                plan.append(("plast", v, q, i))
    for v in DIAL["variants"]:
        for q in DIAL["qs"]:
            for i in range(1, DIAL["n"] + 1):
                plan.append(("dial", v, q, i))
    return plan

def run_model(model, mock_url):
    outfile = os.path.join(OUTDIR, f"results_{model['name']}.jsonl")
    done = set()
    if os.path.exists(outfile):
        with open(outfile, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    done.add((r["block"], r.get("variant"), r["qid"], r["sample"]))
                except Exception:
                    pass
    plan = [p for p in plan_for_model() if (p[0], p[1], p[2], p[3]) not in done]
    if not plan:
        log(f"{model['name']}: ja complet ({len(done)} mostres), es salta")
        return True
    log(f"{model['name']}: {len(done)} fetes, {len(plan)} pendents")
    proc, base_url = start_server(model, mock_url)
    if proc in ("NOFILE", "NOHEALTH"):
        return False
    fails = 0
    try:
        for n, (block, variant, qid, i) in enumerate(plan, 1):
            try:
                r = generate(base_url, model, variant, qid)
                if r["words"] == 0:
                    log(f"{model['name']} {block}/{variant or 'base'}/{qid}#{i} buida "
                        f"(finish={r['finish_reason']}) — reintent amb {MAX_TOKENS_RETRY} tokens")
                    r = generate(base_url, model, variant, qid, max_tokens=MAX_TOKENS_RETRY)
                    if r["words"] == 0:
                        raise RuntimeError(f"resposta buida també amb {MAX_TOKENS_RETRY} tokens "
                                           f"(finish={r['finish_reason']})")
                rec = {"model": model["name"], "block": block, "variant": variant,
                       "qid": qid, "sample": i, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
                rec.update(r)
                with open(outfile, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fails = 0
                log(f"{model['name']} {block}/{variant or 'base'}/{qid}#{i} ok "
                    f"words={r['words']} t={r['elapsed_s']}s ({n}/{len(plan)})")
                if n == 1:
                    log(f"{model['name']} FUM: «{r['content'][:180]}…»")
            except Exception as e:
                fails += 1
                log(f"{model['name']} {block}/{variant or 'base'}/{qid}#{i} ERROR ({fails}): {e}")
                if fails >= FAILS_TO_SKIP:
                    log(f"{model['name']}: {FAILS_TO_SKIP} errors seguits — model saltat")
                    return False
                time.sleep(10)
        return True
    finally:
        if proc and proc not in ("NOFILE", "NOHEALTH"):
            proc.terminate()
            kill_servers()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", default=None, help="URL d'un servidor de prova; no llança llama-server")
    ap.add_argument("--models", nargs="*", default=None, help="subconjunt de models pel nom")
    args = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    total = len(plan_for_model()) * len(MODELS)
    log(f"=== TANDA BANC DE CATALÀ v3 — {len(MODELS)} models × {len(plan_for_model())} = {total} generacions ===")
    results = {}
    for model in MODELS:
        if args.models and model["name"] not in args.models:
            continue
        results[model["name"]] = run_model(model, args.mock)
    if not args.mock:
        kill_servers()
    ok = [k for k, v in results.items() if v]
    ko = [k for k, v in results.items() if not v]
    log(f"=== FI DE TANDA === complets: {', '.join(ok) or 'cap'} | incidències: {', '.join(ko) or 'cap'}")
    with open(os.path.join(OUTDIR, "DONE.txt"), "w", encoding="utf-8") as f:
        f.write(f"complets: {ok}\nincidencies: {ko}\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))
    main()
