# Resultats CLAM en maquinari local — condicions i lectura

Resultats de les tasques d'avaluació de [Softcatala/ai-eval-catalan](https://github.com/Softcatala/ai-eval-catalan) executades a «la Felícia»: un Framework Desktop amb AMD Ryzen AI Max+ 395 (16c/32t, Radeon 8060S integrada, 128 GB de memòria unificada, ~256 GB/s), Fedora 44, llama.cpp amb backend Vulkan/RADV. L'orquestrador d'aquesta carpeta (`clam_run.py`) serveix cada model amb llama-server i executa el harness de Softcatalà sense tocar-ne cap mètrica.

## Per què aquests models

La taula publicada de Softcatalà cobreix models executables en RAM de consum. Una màquina de 128 GB de memòria unificada permet mesurar-ne de més grossos amb el mateix temari:

| Model | Quantització servida | Per què |
|---|---|---|
| gpt-oss-120b | MXFP4 (de fàbrica) | no cobert per la taula publicada |
| Qwen3.6-35B-A3B | Q4_K_M | no cobert |
| Mistral Small 4 (119B MoE) | UD-Q4_K_M (Unsloth) | no cobert |
| Apertus-8B-Instruct-2509 | Q8_0 | no cobert |
| ALIA-40b-instruct-2601 | Q8_0 (únic GGUF oficial) | no cobert |
| Muse Glimmer 30B | UD-Q4_K_XL (Unsloth) | **àncora**: quantització idèntica a la de la taula publicada |
| Qwen3.8-27B | UD-Q4_K_XL (Unsloth) | àncora (la taula publicada usa UD-Q4_K_M) |
| Gemma 4 26B-A4B | UD-Q4_K_M (Unsloth) | àncora (la taula publicada usa bartowski Q4_K_M) |

## Condicions — llegiu això abans de comparar números

Aquests resultats i els de la taula publicada de Softcatalà **no són directament barrejables** sense tenir present:

1. **Quantitzacions**: la taula publicada fa servir Q4_K_M pla; aquí hi ha quantitzacions dinàmiques d'Unsloth (UD), MXFP4 de fàbrica i Q8_0 segons el model (columna de dalt). L'àncora de quantització idèntica és Muse Glimmer 30B.
2. **Maquinari i backend** diferents (memòria unificada + Vulkan/RADV).
3. **Raonament**: desactivat, la mateixa condició que documenta Softcatalà (el harness l'imposa a cada petició). Excepció: **gpt-oss-120b**, que pel format Harmony no pot desactivar-lo i va córrer amb l'esforç al mínim — vegeu `gpt-oss-excepcio.md`.
4. **Versions**: harness i conjunts de dades en la versió del repositori del 13/09/2026; taula publicada de referència, versió del 06/09/2026.

Les tres àncores existeixen exactament per mesurar l'efecte agregat d'aquestes diferències: si els seus CLAM re-executats aquí queden a prop dels publicats, la comparació de la resta és raonable, sempre amb aquest marge com a barra d'error implícita.

## Contingut

- `clam_run.py` — orquestrador: registra els models al harness, serveix cadascun amb llama-server i executa `run_evals.py` contra el servidor propi (`--llama-server-url`).
- `resultats/` — els JSON per model tal com els escriu el harness (`results_*_felicia.json`) i la taula agregada amb la validació d'àncores (`RESULTATS.md`).
- `gpt-oss-excepcio.md` — el tractament excepcional de gpt-oss-120b i el pedaç del harness que el fa mesurable, ofert com a contribució upstream.

## Reproducció

Amb el harness de Softcatalà clonat i el seu entorn instal·lat (`uv sync` dins de `llm/`; Python ≤3.13), i els GGUF al disc: `python3 clam_run.py`. Cada model necessita d'una a dotze hores segons la seva velocitat de generació; l'orquestrador els encadena i és reprendible (el harness salta els models amb resultats ja escrits).
