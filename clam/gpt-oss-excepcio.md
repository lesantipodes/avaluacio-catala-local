# gpt-oss-120b: tractament excepcional i pedaç

## El problema

La condició comuna de la tanda és **raonament desactivat**: el harness de Softcatalà l'imposa a cada petició (`reasoning_effort: "none"` + `chat_template_kwargs: {"enable_thinking": false}`), de manera que cap configuració del servidor no hi pot intervenir. El format **Harmony** de gpt-oss, però, no té mode sense raonament: el model emet sempre un segment d'anàlisi (~85 tokens fins i tot amb l'esforç al mínim) abans de la resposta final. Amb els pressupostos de generació de les tasques curtes (`max_new_tokens=16` al CatCoLA, 64 al CLUB), el segment de raonament consumia tot el pressupost i el `content` arribava buit: **100% de respostes invàlides**, no per incapacitat del model sinó per aritmètica de tokens.

## La solució

El mateix harness ja resol aquest cas dos cops: per a Muse Glimmer (esforç baix i `max_tokens` mínim de 256, amb un comentari que descriu exactament aquest mecanisme) i per a gemini-3 (esforç «none» puja a «low», marge de 1024). El pedaç afegeix la tercera branca del mateix patró a `inference_params` (`llm/inference.py`):

```diff
         if "muse-glimmer" in model_name:
             params["chat_template_kwargs"]["reasoning_strength"] = "low"
             # [comentari original del harness sobre el segment de raonament de Muse]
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

No toca cap mètrica, cap prompt ni cap conjunt de dades: només la capa d'adaptació per model on el harness ja fa ajustos equivalents.

## Validació

Prova curta (20 mostres de CatCoLA) abans i després del pedaç: `invalid_rate` 1,0 → **0,0**, cobertura 0 → 1,0. La tanda completa (400 mostres per tasca) va acabar amb 0 respostes invàlides a totes les proves.

## Què vol dir per a la comparabilitat

El número de gpt-oss d'aquesta carpeta correspon a **raonament al mínim**, no a raonament desactivat com els altres set models. És l'aproximació màxima possible a la condició comuna que l'arquitectura del model permet, i per això el marquem amb asterisc a la taula i no el considerem estrictament comparable. L'alternativa era excloure'l; hem preferit el número documentat.

Aquest pedaç s'ofereix com a contribució al repositori de Softcatalà, per si volen cobrir gpt-oss a la seva taula.
