#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
COMPROVACIÓ DELS COMPTADORS DELS RESULTATS — v1, 11/12/2026

Una nota calculada sobre una part de les mostres no és comparable amb una de calculada sobre totes.
Aquest guió llegeix tots els JSON de resultats del repositori i avisa de cada cas en què les mostres
puntuades no són les demanades. S'ha de passar abans de publicar cap taula.

Motiu: fins a l'11/12/2026 la traducció de l'Inkling 2 Mini va constar en aquest repositori amb una nota
calculada sobre 74-168 frases de 400. El harness de Softcatalà del 30/09/2026 treia de COMET les
respostes buides, i el camp «n» del JSON ho deia; ningú no l'havia llegit.

  python3 comprova_resultats.py            llista les incidències; codi de sortida 1 si n'hi ha de no declarades
  python3 comprova_resultats.py --tot      llista també els fitxers sense incidències

Què mira:
  harness (clam/resultats/*.json, flores/resultats/harness/*.json)
    FLORES    «n» contra «sample_len», per direcció
    CatCoLA   «n_invalid» (l'MCC es calcula només sobre les respostes vàlides)
    IFEval, Mantinc   «n_errors»; Mantinc, a més, «api_or_empty_fail»
    qualsevol prova amb el camp «error»
  guions propis (flores/resultats/*/…/*.jsonl)
    400 línies per direcció, respostes buides, errors, i que «n» de resultats.json sigui el nombre de línies
DECLARADES: incidències conegudes i explicades als documents; es llisten però no fan fallar la comprovació.
"""
import glob, json, os, sys
ARREL = os.path.dirname(os.path.abspath(__file__))
N = 400
DECLARADES = {   # (fitxer, prova): on s'explica
    ("results_alia_40b_felicia.json", "catcola"): "clam/resultats/RESULTATS.md (9,2% de respostes invàlides de l'ALIA-2601)",
    ("results_inkling2_mini_low_felicia.json", "catcola"): "clam/excepcions-harness.md (0,75% d'invàlides)",
    ("results_inkling2_mini_low_felicia.json", "flores"): "clam/resultats/RESULTATS.md (execució no vàlida, substituïda per la repetició)",
    ("flores8_inkling2_mini_felicia.json", "flores"): "flores/RESULTATS.md (execució no vàlida, conservada com a registre)",
    ("flores8_gpt_oss_120b_felicia.json", "flores"): "flores/RESULTATS.md (22 frases; substituïda per la repetició)",
    ("flores8_muse_glimmer_30b_felicia.json", "flores"): "flores/RESULTATS.md (5 frases de 3.200)",
    ("flores8_small4_felicia.json", "flores"): "flores/RESULTATS.md (3 frases de 3.200)",
    ("results_gpt_oss_120b_felicia.json", "flores"): "clam/resultats/RESULTATS.md (1 frase de 1.600)",
    ("results_muse_glimmer_30b_felicia.json", "flores"): "clam/resultats/RESULTATS.md (2 frases de 1.600)",
    ("results_small4_felicia.json", "flores"): "clam/resultats/RESULTATS.md (1 frase de 1.600)",
}
def harness(f):
    out = []
    B = json.load(open(f, encoding="utf-8")).get("benchmarks", {})
    for prova, v in B.items():
        if not isinstance(v, dict): continue
        if prova == "flores":
            for t, s in v.items():
                d = t.replace("catalan_bench_flores_", "")
                if "error" in s: out.append(("flores", f"{d}: ERROR {str(s['error'])[:60]}"))
                elif s.get("n") != s.get("sample_len"): out.append(("flores", f"{d}: {s.get('n')} frases puntuades de {s.get('sample_len')}"))
            continue
        if "error" in v: out.append((prova, f"ERROR {str(v['error'])[:60]}"))
        if v.get("n_invalid"): out.append((prova, f"{v['n_invalid']} respostes invàlides de {v.get('n')}"))
        if v.get("n_errors"): out.append((prova, f"{v['n_errors']} errors de servidor de {v.get('n')}"))
        if v.get("api_or_empty_fail,none"): out.append((prova, f"respostes buides o fallades: {v['api_or_empty_fail,none']:.3f}"))
    return out
def propi(carpeta):
    out = []; rj = os.path.join(carpeta, "resultats.json")
    R = json.load(open(rj, encoding="utf-8")) if os.path.exists(rj) else {}
    for f in sorted(glob.glob(os.path.join(carpeta, "**", "*-*.jsonl"), recursive=True)):
        if os.path.basename(os.path.dirname(f)) == "prova": continue      # proves curtes de 20 frases: no són resultats
        d = os.path.basename(f)[:-6]; m = os.path.basename(os.path.dirname(f))
        X = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
        r = (R.get(m) or R).get(d, {}) if isinstance(R.get(m, R), dict) else {}
        nom = f"{m}/{d}" if os.path.dirname(f) != carpeta else d
        if len(X) != N: out.append((nom, f"{len(X)} línies en lloc de {N}"))
        bu = sum(1 for x in X if not (x.get("mt") or "").strip()); er = sum(1 for x in X if "error" in x or "\u0000" in (x.get("mt") or ""))
        if er: out.append((nom, f"{er} errors"))
        if bu and r.get("buides") != bu: out.append((nom, f"{bu} respostes buides que resultats.json no declara"))
        if r and r.get("n") != len(X): out.append((nom, f"resultats.json diu n={r.get('n')} i el fitxer té {len(X)} línies"))
    return out
def main():
    tot = "--tot" in sys.argv; greus = 0; fitxers = 0
    for f in sorted(glob.glob(os.path.join(ARREL, "clam", "resultats", "*.json")) + glob.glob(os.path.join(ARREL, "flores", "resultats", "harness", "*.json"))):
        fitxers += 1; inc = harness(f); b = os.path.basename(f)
        if not inc and tot: print(f"OK        {b}")
        for prova, text in inc:
            dec = DECLARADES.get((b, prova)); greus += dec is None
            print(("DECLARADA " if dec else "ATENCIÓ   ") + f"{b} · {prova} · {text}" + (f"  [{dec}]" if dec else ""))
    for c in sorted(glob.glob(os.path.join(ARREL, "flores", "resultats", "*"))):
        if not os.path.isdir(c) or os.path.basename(c) == "harness": continue
        fitxers += 1; inc = propi(c)
        if not inc and tot: print(f"OK        flores/resultats/{os.path.basename(c)}/")
        for nom, text in inc:
            greus += 1; print(f"ATENCIÓ   flores/resultats/{os.path.basename(c)} · {nom} · {text}")
    print(f"{fitxers} fitxers i carpetes revisats · incidències no declarades: {greus}")
    sys.exit(1 if greus else 0)
if __name__ == "__main__":
    main()
