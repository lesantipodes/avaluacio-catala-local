# Tractaments excepcionals i pedaços del harness (ai-eval-catalan)

*Substitueix i amplia `gpt-oss-excepcio.md` (setembre 2026). Estat: 13/12/2026 (harness actualitzat a la versió del 04/12/2026; afegit l'apartat 6).*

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

## 4. FLORES ampliat: vuit direccions més — pedaç (d), 08/12/2026 (`llm/model.py`)

El harness mesura quatre direccions de FLORES. Les tasques de lm-eval per a alemany, francès, italià i portuguès ja existeixen (`catalan_bench_flores_de-ca`, etc.), però `model.py` no les admet. El pedaç, aplicat per `../flores/flores_run_v1.py --pedac`, fa dues insercions: els camps d'origen de les quatre llengües a `_FLORES_SOURCE_FIELDS`, i la lectura de la variable d'entorn `FLORES_TASKS`, que substitueix la llista de direccions. Sense la variable, el harness es comporta exactament com abans; els resultats de la tanda ampliada van a fitxers propis (`evals/flores8_*.json`). Còpia prèvia: `model.py.pre-flores-20261208`.

## 5. Defecte de la versió del 30/09/2026: les respostes buides no es puntuaven a FLORES

*Actualització del 13/12/2026: el harness d'aquesta màquina és ara a la versió del 04/12/2026 (`7a9f1ea`), que ja porta la correcció de Softcatalà. Tots els resultats d'aquest repositori obtinguts pel harness fins a l'11/12/2026 es van mesurar amb la versió del defecte. El que segueix descriu què va passar.*

**No és un pedaç nostre: és un defecte del harness en la versió amb què es van fer les tandes de novembre i desembre, i va falsejar un resultat publicat en aquest repositori.**

A `_comet_example` (`llm/model.py`), una frase amb la resposta buida es treu del càlcul de COMET (`if not all((source, reference, hypothesis)): return None`). Softcatalà ho va corregir el 14/10/2026: des de llavors la resposta buida es puntua com a traducció fallida. D'altra banda, la tasca de FLORES de lm-eval atura la generació al primer salt de línia. En un model que escriu sempre una traça de raonament abans de respondre, el tall pot caure dins de la traça i la resposta arriba buida.

Mesurat l'11/12/2026 amb l'Inkling 2 Mini, 20 frases per direcció (de-ca i ca-de): sense el tall, 0 respostes buides de 20 i de 20; amb el tall, 15 de 20 i 15 de 20. El model raona a totes les peticions, amb el servidor en `--reasoning off` o sense, uns 300 tokens per frase.

Efecte sobre els resultats:

| Execució | Frases puntuades (de 400 per direcció) |
|---|---|
| Inkling 2 Mini, CLAM del 25–27/11 | en-ca 74 · ca-en 165 · es-ca 115 · ca-es 168 |
| Inkling 2 Mini, FLORES ampliat del 10/12 | 96–172 |
| gpt-oss-120b, FLORES ampliat del 10/12 | 389–400 (22 frases sense puntuar de 3.200) |
| gpt-oss-120b, Muse Glimmer i Mistral Small 4, CLAM | 399 en una o dues direccions |
| la resta | 400 |

Les execucions de l'Inkling no són vàlides i s'han substituït per una repetició amb `../flores/flores_inkling_v1.py` (sense el tall, amb totes les respostes desades i les 400 frases puntuades); el gpt-oss s'ha repetit pel mateix camí. Vegeu `resultats/RESULTATS.md` i `../flores/RESULTATS.md`.

**Regla:** cada direcció del JSON porta `n` (frases puntuades) i `sample_len` (frases demanades); si no coincideixen, la nota no és comparable. `../comprova_resultats.py` ho revisa per a tots els fitxers del repositori.

Nota sobre el Muse Glimmer: el harness ja li aplica de fàbrica un tractament semblant al dels nostres pedaços (a) i (b) (`reasoning_strength: "low"`, marge de 256 tokens). Són tres, doncs, els models d'aquest repositori que es mesuren raonant.

## 6. Desar les mostres — pedaç (e), 13/12/2026 (`llm/mostres_felicia.py`, `llm/llamaserver.py`, `llm/model.py`)

El harness només desa les notes; de les respostes del model no en queda res. Per això el defecte de l'apartat 5 va passar dues setmanes sense que ningú el veiés: no hi havia cap traducció per mirar. El pedaç fa que, si existeix la variable d'entorn `MOSTRES_FITXER`, s'hi escrigui en format JSONL:

- per a les proves que criden el servidor directament (STS-ca, CatCoLA, CLUB, CaSum), la petició sencera i la resposta sencera: text, traça de raonament, motiu de final i tokens;
- per a les que passen per lm-eval (FLORES, IFEval-ca, Mantinc), les mostres que lm-eval retorna: document, instrucció, resposta crua i filtrada. De cada frase de FLORES es conserven només les dues llengües de la direcció (lm-eval hi posa les dues-centes del conjunt de dades).

Sense la variable, el harness es comporta exactament com abans. Un error en desar no atura mai una tanda: s'avisa i es continua. No toca cap mètrica, cap instrucció ni cap conjunt de dades.

```diff
 # llm/llamaserver.py
+import mostres_felicia
 ...
-        return call_with_retries(
+        _resposta = call_with_retries(
             _request,
             f"llama-server request to {path}",
             retries=self.max_retries,
         )
+        mostres_felicia.directa(path, payload_data, _resposta)
+        return _resposta

 # llm/model.py
+import mostres_felicia
 ...                                   (run_flores)
+    mostres_felicia.lm_eval(results)
     comet_model = _load_comet_model()
 ...                                   (IFEval-ca i Mantinc)
-            log_samples=False,
+            log_samples=bool(os.environ.get("MOSTRES_FITXER")),
 ...
+    mostres_felicia.lm_eval(results)
     score = results["results"].get(task_name, {})
```

El fitxer `mostres_felicia.py` (el que escriu i retalla) i l'aplicació del pedaç amb àncores comprovades són dins de `harness_actualitza.py --pedac-mostres` i `--mostres-v2`. L'orquestrador `clam_run.py` posa la variable, deixa un fitxer per model, i en acabar cada model llegeix el JSON de resultats i avisa de tota nota calculada sobre menys mostres de les demanades.

**Validació (13/12/2026).** Qwen4-35B-A3B, CatCoLA i FLORES en-ca, amb el harness del 30/09 i amb l'actualitzat i apedaçat, el mateix dia: FLORES en-ca 0,87545 en tots dos casos, idèntic al resultat publicat del 06/12; CatCoLA MCC 0,3291 en tots dos, contra 0,3156 del 06/12. D'aquí surt també una dada de repetibilitat: la traducció pel harness és determinista; a CatCoLA una resposta de 400 pot canviar d'una execució a l'altra, i una sola resposta mou l'MCC 0,013.

## Actualitzar el harness conservant els pedaços

Des del 13/12/2026 no es fa `git pull` a mà: `harness_actualitza.py --actualitza` comprova que no hi ha res en marxa, fa una còpia, assaja els pedaços locals sobre la versió nova en una còpia de treball a part i només llavors ho aplica; si alguna comprovació final falla, torna a la versió anterior. `--estat` només llegeix i diu quina versió hi ha i quins pedaços hi són. El procediment manual anterior es conserva a sota.

## Reaplicació després de `git pull` (procediment anterior al 13/12/2026)

Els pedaços són locals i el `git pull` del harness els pot desfer. Còpies de seguretat al costat dels fitxers: `inference.py.orig` (abans del pedaç a), `inference.py.pre-inkling-20261125` i `model.py.pre-inkling-20261125` (abans dels pedaços b i c). Procediment: després del `git pull`, comprovar `grep -n '"gpt-oss" in model_name\|"inkling" in model_name' llm/inference.py` i `grep -n 'CLUB QA: resposta buida' llm/model.py`; si falta alguna branca, reaplicar el diff corresponent (els guions d'aplicació amb àncora i `assert` són a la conversa del projecte i al manual de models locals v1.3, §11). Prova de validació: `python3 ~/clam_run_v7.py --models <model> --n-samples 20 --benchmarks catcola` ha de donar `invalid_rate` < 0,1.

Historial: pedaç (a) aplicat el 14/09/2026 i reaplicat el 30/09/2026; pedaços (b) i (c) aplicats el 25/11/2026; pedaç (d), el 08/12/2026; harness actualitzat i pedaç (e), el 13/12/2026.

Aquests pedaços s'ofereixen com a contribució al repositori de Softcatalà.
