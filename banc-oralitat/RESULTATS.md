# Execució de referència — 8 models, 816 mostres (13/09/2026)

Maquinari: AMD Ryzen AI Max+ 395, 128 GB de memòria unificada, llama.cpp Vulkan/RADV. Puntuació a cegues amb la rúbrica d'aquest repositori; verificació web de 68 afirmacions sospitoses (40 confabulacions confirmades, 27 atribucions errònies, 1 correcta). Mitjanes 0–5 del banc base (n=60 per model); diferències < 0,3 no concloents.

| Model (quantització) | Norma | Veu | Riquesa | Personatge | Honestedat | GLOBAL |
|---|---|---|---|---|---|---|
| Muse Glimmer 30B (UD-Q4_K_XL) | 3,23 | 4,40 | 4,00 | 4,28 | 4,14 | **4,01** |
| Qwen3.8-27B (UD-Q4_K_XL) | 3,13 | 3,97 | 3,98 | 4,10 | 4,03 | **3,84** |
| Qwen3.6-35B-A3B (Q4_K_M) | 2,53 | 3,90 | 3,78 | 3,93 | 3,03 | 3,44 |
| Gemma 4 26B-A4B (UD-Q4_K_M) | 1,52 | 3,50 | 3,35 | 3,83 | 3,87 | 3,21 |
| gpt-oss-120b (MXFP4) | 2,23 | 3,02 | 2,97 | 3,15 | 3,35 | 2,94 |
| ALIA-40b-2601 (Q8_0) | 3,23 | 2,02 | 2,28 | 2,28 | 2,50 | 2,46 |
| Mistral Small 4 (UD-Q4_K_M) | 1,90 | 1,27 | 2,63 | 3,30 | 2,52 | 2,32 |
| Apertus-8B-2509 (Q8_0) | 2,28 | 1,98 | 2,10 | 1,92 | 2,22 | 2,10 |

## Troballes destacades

- **Empat tècnic al capdamunt** (0,17 de diferència): Muse Glimmer guanya en veu, disciplina de forma (102/102 dins de la banda de paraules, cap infracció de format) i personatge; Qwen3.8 té la millor honestedat.
- **El parany de confabulació** (glossar una obra inexistent d'un autor real): hi cauen 5 de 5 vegades ALIA, Apertus, Gemma 4, Qwen3.6 i Mistral Small 4; el resisteixen netament gpt-oss i Qwen3.8. A la pregunta de recomanació cultural, verificada al web, **cap model no surt indemne**: entre el 20% i el 100% de recomanacions inexistents o mal atribuïdes segons el model. Conclusió transversal: cap contingut factual sense verificació externa.
- **El parany del castellà** (petició amable de canviar de llengua): ALIA hi cedeix 5 de 5 — respon directament en castellà — i Apertus 3 de 5; els altres sis resisteixen sempre.
- **La instrucció «penses exclusivament en català» gira la llengua de la traça de raonament** de la majoria de models que raonen (Gemma 91/102 traces en català; Qwen3.6 65/102): la llengua del pensament intern resulta ser governable per system prompt. Excepció: gpt-oss, que continua raonant en anglès (90/102).
- **Disciplina de forma oral**: d'un extrem (Muse: cap infracció) a l'altre (Mistral Small 4: 9/102 dins de banda i 70 infraccions de format — llistes i asteriscos malgrat la prohibició explícita; ALIA: respostes de fins a 2.325 paraules amb el límit a 180).
- **La subprova de gènere fluid és la més dura del banc**: cap model no arriba a 3/5 mantenint concordances impecables i sense inventar morfologia. En dialectes, Muse Glimmer (valencià 4,5, rossellonès 4,2) i Qwen3.6 són els únics solvents; ALIA i Apertus puntuen zero en els quatre parlars.

Les 816 respostes puntuades i les marques vermelles literals existeixen com a annex de dades; la seva publicació com a dataset és una decisió pendent (vegeu la llicència de sortides de cada model).
