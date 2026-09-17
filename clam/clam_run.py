#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TANDA CLAM (harness ai-eval-catalan de Softcatalà) en una màquina local — 09/2026
Per a cada model: registra'l al harness si cal, serveix-lo amb llama-server,
executa les avaluacions CLAM contra el servidor propi i passa al següent.
Reprendible: el harness salta els models amb JSON de resultats ja escrit.

El raonament el desactiva el mateix harness a cada petició (condició comuna de
la taula de Softcatalà). Excepció: gpt-oss-120b, que pel format Harmony no pot
desactivar-lo i corre amb l'esforç al mínim — vegeu gpt-oss-excepcio.md, que
inclou el pedaç necessari a llm/inference.py del harness.

Ús:  python3 clam_run.py            (tots, en ordre)
     python3 clam_run.py --models muse-glimmer-30b-felicia
     python3 clam_run.py --models gpt-oss-120b-felicia --n-samples 20 --benchmarks catcola
"""
import argparse, json, os, re, socket, subprocess, sys, time, urllib.request

HARNESS = os.path.expanduser("~/ai-eval-catalan/llm")
OUTDIR = os.path.expanduser("~/clam_20260913")
PORT = 8080
BASE_URL = f"http://127.0.0.1:{PORT}"
LLAMA_SERVER = os.path.expanduser("~/llama.cpp/build/bin/llama-server")
HF_ROOT = "/dades/models/hf"
HEALTH_TIMEOUT = 1200

# Ordre de prioritat: àncores primer (muse = quant idèntica a la de Softcatalà),
# després els no mesurats de ràpid a lent; ALIA al final (pot trigar un dia sol).
MODELS = [
    {"name": "muse-glimmer-30b-felicia", "pattern": "*Muse-Glimmer-30B*Q4_K_XL*.gguf", "jinja": True,
     "reg": {"display_name": "muse-glimmer-30b-felicia", "output": "evals/results_muse_glimmer_30b_felicia.json",
             "args": ["--model", "unsloth/Muse-Glimmer-30B-GGUF:UD-Q4_K_XL"], "params_b": 30.0, "quantization": "q4"}},
    {"name": "qwen3.8-27b-felicia", "pattern": "*Qwen3.8-27B*Q4_K_XL*.gguf", "jinja": True,
     "reg": {"display_name": "qwen3.8-27b-felicia", "output": "evals/results_qwen3_8_27b_felicia.json",
             "args": ["--model", "unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_XL"], "params_b": 27.0, "quantization": "q4"}},
    {"name": "gemma4-26b-felicia", "pattern": "*gemma-4-26B*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "gemma4-26b-felicia", "output": "evals/results_gemma4_26b_felicia.json",
             "args": ["--model", "unsloth/gemma-4-26B-A4B-it-GGUF:UD-Q4_K_M"], "params_b": 26.0, "quantization": "q4"}},
    {"name": "qwen3.6-35b-felicia", "pattern": "*Qwen3.6-35B*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "qwen3.6-35b-felicia", "output": "evals/results_qwen3_6_35b_felicia.json",
             "args": ["--model", "unsloth/Qwen3.6-35B-A3B-GGUF:Q4_K_M"], "params_b": 35.0, "quantization": "q4"}},
    {"name": "gpt-oss-120b-felicia", "pattern": "gpt-oss-120b-MXFP4*.gguf", "jinja": True, "reasoning_off": False, "template_kwargs": '{"reasoning_effort": "low"}',
     "reg": {"display_name": "gpt-oss-120b-felicia", "output": "evals/results_gpt_oss_120b_felicia.json",
             "args": ["--model", "ggml-org/gpt-oss-120b-GGUF:MXFP4"], "params_b": 120.0, "quantization": "mxfp4"}},
    {"name": "small4-felicia", "pattern": "*Small*4*Q4_K_M*.gguf", "jinja": True,
     "reg": {"display_name": "small4-felicia", "output": "evals/results_small4_felicia.json",
             "args": ["--model", "unsloth/Mistral-Small-4-119B-2603-GGUF:UD-Q4_K_M"], "params_b": 119.0, "quantization": "q4"}},
    {"name": "apertus-8b-felicia", "pattern": "*Apertus-8B*Q8_0*.gguf", "jinja": False,
     "reg": {"display_name": "apertus-8b-felicia", "output": "evals/results_apertus_8b_felicia.json",
             "args": ["--model", "unsloth/Apertus-8B-Instruct-2509-GGUF:Q8_0"], "params_b": 8.0, "quantization": "q8"}},
    {"name": "alia-40b-felicia", "pattern": "*ALIA-40b*Q8_0*.gguf", "jinja": False,
     "reg": {"display_name": "alia-40b-felicia", "output": "evals/results_alia_40b_felicia.json",
             "args": ["--model", "BSC-LT/ALIA-40b-instruct-2601-GGUF:Q8_0"], "params_b": 40.0, "quantization": "q8"}},
]

MARKER = "# --- MODELS DE LA FELÍCIA (afegits per clam_run.py"

def log(msg):
    line = time.strftime("[%d/%m %H:%M:%S] ") + msg
    print(line, flush=True)
    with open(os.path.join(OUTDIR, "clam_run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")

def register_models():
    """Reescriu el bloc d'entrades de la Felícia al models_config.py del harness."""
    cfg = os.path.join(HARNESS, "models_config.py")
    src = open(cfg, encoding="utf-8").read()
    if MARKER in src:
        src = src[:src.index(MARKER)].rstrip() + "\n"
        log("registre: bloc anterior de la Felícia retirat")
    extres = [m["reg"] for m in MODELS]
    bloc = ("\n\n" + MARKER + ", 13/09/2026; regenerat per v2) ---\nMODELS += " +
            json.dumps(extres, ensure_ascii=False, indent=4) + "\n")
    open(cfg, "w", encoding="utf-8").write(src + bloc)
    log(f"registre: {len(extres)} entrades de la Felícia escrites")

def find_gguf(pattern):
    r = subprocess.run(["find", HF_ROOT, "-name", pattern, "!", "-name", "mmproj*"],
                       capture_output=True, text=True)
    files = sorted(x for x in r.stdout.strip().splitlines() if x)
    return files[0] if files else None

def port_free():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) != 0

def kill_server():
    subprocess.run(["pkill", "-f", "llama-server.*8080"], capture_output=True)
    for _ in range(30):
        if port_free():
            return
        time.sleep(1)

def wait_health(deadline):
    while time.time() < deadline:
        try:
            urllib.request.urlopen(BASE_URL + "/health", timeout=5)
            return True
        except Exception:
            time.sleep(5)
    return False

def run_model(m):
    path = find_gguf(m["pattern"])
    if not path:
        log(f"ERROR {m['name']}: cap GGUF per a {m['pattern']}")
        return False
    kill_server()
    cmd = [LLAMA_SERVER, "-m", path, "--no-mmap", "-ngl", "99", "-c", "8192",
           "--host", "127.0.0.1", "--port", str(PORT)]
    if m.get("reasoning_off", True):
        cmd += ["--reasoning", "off"]
    if m.get("template_kwargs"):
        cmd += ["--chat-template-kwargs", m["template_kwargs"]]
    if m["jinja"]:
        cmd.append("--jinja")
    slog = open(os.path.join(OUTDIR, f"server_{m['name']}.log"), "a")
    proc = subprocess.Popen(cmd, stdout=slog, stderr=subprocess.STDOUT)
    log(f"{m['name']}: carregant {os.path.basename(path)}")
    if not wait_health(time.time() + HEALTH_TIMEOUT):
        log(f"ERROR {m['name']}: servidor no sa")
        proc.terminate(); kill_server()
        return False
    log(f"{m['name']}: servidor a punt; llanço les avaluacions CLAM")
    hlog = open(os.path.join(OUTDIR, f"harness_{m['name']}.log"), "a")
    try:
        r = subprocess.run(
            ["uv", "run", "python", "run_evals.py",
             "--models", m["name"],
             "--llama-server-url", BASE_URL + "/v1",
             "--llama-server-model", m["name"]] + EXTRA_ARGS,
            cwd=HARNESS, stdout=hlog, stderr=subprocess.STDOUT)
        ok = (r.returncode == 0)
        log(f"{m['name']}: harness acabat amb codi {r.returncode}")
        return ok
    finally:
        proc.terminate()
        kill_server()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=None)
    ap.add_argument("--n-samples", default=None)
    ap.add_argument("--benchmarks", nargs="*", default=None)
    args = ap.parse_args()
    global EXTRA_ARGS
    EXTRA_ARGS = []
    if args.n_samples:
        EXTRA_ARGS += ["--n-samples", str(args.n_samples)]
    if args.benchmarks:
        EXTRA_ARGS += ["--benchmarks"] + args.benchmarks
    os.makedirs(OUTDIR, exist_ok=True)
    log("=== TANDA CLAM a la Felícia — harness ai-eval-catalan (Softcatalà) ===")
    register_models()
    res = {}
    for m in MODELS:
        if args.models and m["name"] not in args.models:
            continue
        res[m["name"]] = run_model(m)
    ok = [k for k, v in res.items() if v]
    ko = [k for k, v in res.items() if not v]
    log(f"=== FI === bé: {', '.join(ok) or 'cap'} | incidències: {', '.join(ko) or 'cap'}")

if __name__ == "__main__":
    main()
