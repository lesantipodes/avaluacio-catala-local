# Tractaments excepcionals i pedaços del harness (ai-eval-catalan)

*Substitueix i amplia `gpt-oss-excepcio.md` (setembre 2026). Estat: 26/11/2026.*

La condició comuna de la tanda és **raonament desactivat**: el harness de Softcatalà l'imposa a cada petició (`reasoning_effort: "none"` + `chat_template_kwargs: {"enable_thinking": false}`). Dos models del planter no tenen mode sense raonament i, amb els pressupostos de generació de les tasques curtes (`max_new_tokens=16` al CatCoLA, 64 al CLUB), el segment de raonament consumia tot el pressupost i el `content` arribava buit: **100% de respostes invàlides** per aritmètica de tokens, no per incapacitat del model. El harness ja resol aquest cas per a Muse Glimmer (esforç baix, `max_tokens` ≥ 256) i gemini-3 («none» → «low», marge 1024); els nostres pedaços afegeixen branques del mateix patró a `inference_params` (`llm/inference.py`), més un canvi de robustesa a `llm/model.py`.

Cap pedaç toca mètriques, prompts ni conjunts de dades. Els dos models afectats es marquen amb asterisc a la taula de resultats: el seu número correspon a **raonament al mínim**, no a raonament desactivat, i no es consideren estrictament comparables. L'alternativa era excloure'ls; hem preferit el número documentat.

## 1. gpt-oss-120b (format Harmony) — pedaç (a), 14/09/2026

Harmony emet sempre un segment d'anàlisi (~85 tokens amb l'esforç al mínim) abans de la resposta final.

```diff
         if "muse-glimmer" in model_name:
             params["chat_template_kwargs"]["reasoning_strength"] = "low"
             params["max_tokens"] = max(params["max_tokens"], 256)
+        if "gpt-oss" in model_name:
+            # gpt-oss (Harmony format) always emits a reasoning segment before
+            # the final answer and has no non-reasoning mode.  Same treatment
+            # as muse-glimmer above and gemini-3 below: minimum effort and
+            # enough headroom for the answer to fit after the reasoning.
+            params["reasoning_effort"] = "low"
+            params["chat_template_kwargs"] = {"reasoning_effort": "low"}
+            params["max_tokens"] = max(params["max_tokens"], 1024)
```

Validació: prova curta (20 mostres de CatCoLA) `invalid_rate` 1,0 → 0,0; tanda completa amb 0 respostes invàlides.

## 2. Inkling 2 Mini (looped transformer) — pedaç (b), 25/11/2026

El model raona sempre. `--reasoning off` al servidor i `reasoning_effort: "none"` per API deixen la traça activa igualment (verificat: amb `max_tokens` 80 i 200 la resposta surt buida amb `finish_reason: length`). A esforç `low` respon correctament (una pregunta tipus CatCoLA: ~170 tokens en total). La branca és idèntica a la del gpt-oss, amb marge de **2.048** tokens: amb 1.024, la primera tanda va donar un 5,75% d'invàlids a CatCoLA i una resposta buida a CLUB; amb 2.048, 0,75% i cap.

```diff
+        if "inkling" in model_name:
+            # Inkling 2 Mini (looped transformer): always reasons before the
+            # answer; --reasoning off and reasoning_effort "none" both leave
+            # the trace on and the answer empty at the default budget.
+            # Same treatment as gpt-oss (pedaç Felícia, 25/11/2026).
+            params["reasoning_effort"] = "low"
+            params["chat_template_kwargs"] = {"reasoning_effort": "low"}
+            params["max_tokens"] = max(params["max_tokens"], 2048)
```

(Va just després de la branca del gpt-oss, abans d'`elif provider == "gemini":`.)

## 3. CLUB QA: una resposta buida no avorta la tanda — pedaç (c), 25/11/2026 (`llm/model.py`, `run_club_qa`)

El harness aixeca `RuntimeError` si una resposta de CLUB arriba buida; una sola mostra va avortar una tanda de 3 hores (els altres benchmarks compten el buit com a invàlid i continuen). El pedaç compta la resposta buida com a errònia (EM = 0, F1 = 0) i segueix:

```diff
         raw_pred = model.generate(prompt, max_new_tokens=64).strip()
         if not raw_pred:
-            raise RuntimeError("CLUB QA generation returned an empty response")
+            # Pedaç Felícia (25/11/2026): una resposta buida (traça de raonament
+            # que esgota el pressupost) compta com a resposta errònia (EM=0, F1=0),
+            # en lloc d'avortar tota la tanda. Abans: RuntimeError.
+            print("    [avís] CLUB QA: resposta buida, comptada com a errònia", flush=True)
```

Cap model mesurat abans del 25/11 havia disparat aquesta excepció: no altera cap resultat anterior.

## Reaplicació després de `git pull`

Els tres pedaços són locals i el `git pull` del harness els pot desfer. Còpies de seguretat al costat dels fitxers: `inference.py.orig` (abans del pedaç a), `inference.py.pre-inkling-20261125` i `model.py.pre-inkling-20261125` (abans dels pedaços b i c). Procediment: després del `git pull`, comprovar `grep -n '"gpt-oss" in model_name\|"inkling" in model_name' llm/inference.py` i `grep -n 'CLUB QA: resposta buida' llm/model.py`; si falta alguna branca, reaplicar el diff corresponent (els guions d'aplicació amb àncora i `assert` són a la conversa del projecte i al manual de models locals v1.3, §11). Prova de validació: `python3 ~/clam_run_v7.py --models <model> --n-samples 20 --benchmarks catcola` ha de donar `invalid_rate` < 0,1.

Historial: pedaç (a) aplicat el 14/09/2026 i reaplicat el 30/09/2026 després de l'última actualització del harness; pedaços (b) i (c) aplicats el 25/11/2026.

Aquests pedaços s'ofereixen com a contribució al repositori de Softcatalà.
