# FLORES ampliat — traducció cap al català i des del català, en maquinari local

El CLAM de Softcatalà mesura la traducció en quatre direccions (anglès i castellà, en els dos sentits). Aquesta carpeta hi afegeix **alemany, francès, italià i portuguès**, i mesura amb les mateixes dades i la mateixa mètrica tres menes de model: models generals, traductors especialitzats i els traductors de producció de Softcatalà com a línia de base. Resultats a [`RESULTATS.md`](RESULTATS.md).

Maquinari i motor: els de la carpeta [`../clam/`](../clam/) (AMD Ryzen AI Max+ 395, 128 GB, llama.cpp build 12986 amb Vulkan). Dates: 8–11 de desembre de 2026.

## Mètode comú

- **Dades**: FLORES-200 (`facebook/flores`), partició `devtest`, 400 primeres frases; les mateixes per a tots els models.
- **Mètrica**: COMET `Unbabel/wmt22-comet-da`, a la CPU, lots de 8. La mateixa que fa servir el harness de Softcatalà.
- **Retall**: de cada resposta es puntua la primera línia.

## Tres vies

| Via | Guió | Models | Instrucció | Direccions |
|---|---|---|---|---|
| Harness de Softcatalà | `flores_run_v1.py` | deu models generals | la de la tasca `catalan_bench_flores_*` de lm-eval, amb dos exemples com a torns previs | 8 (de, fr, it, pt) |
| Guió propi | `flores_trad_v3.py` | sis traductors | la que recomana la fitxa de cada model, sense exemples | 12 (de, fr, it, pt, en, es) |
| CTranslate2 | `flores_softcatala_v2.py` | traductors de Softcatalà | cap (models de traducció automàtica neuronal) | 10 (sense portuguès) |

`flores_inkling_v1.py` repeteix la via del harness per a un model que raona sempre, sense el tall al salt de línia (vegeu «Un error i el que n'hem après»).

**Calibratge entre vies.** El guió propi, amb la instrucció i els dos exemples del harness, dona per al Qwen4-35B-A3B 0,8532 (de-ca) i 0,8539 (ca-de), contra 0,8526 i 0,8487 del harness: +0,0006 i +0,0052. Sense els dos exemples, 0,6670 i 0,7510: el model respon sovint amb una capçalera que el retall pren per traducció. Les dues execucions de calibratge són a `resultats/traductors/qwen4-calibra2/` i `qwen4-calibra/`.

**Diferència de tractament que queda.** Els models generals reben dos exemples per frase; els traductors, cap; els de Softcatalà no reben cap instrucció. Les taules es poden llegir juntes amb aquesta reserva.

## Pedaç al harness

`flores_run_v1.py --pedac` afegeix dues coses a `llm/model.py` del harness (i en desa una còpia abans): els camps d'origen de FLORES per a alemany, francès, italià i portuguès, i la variable d'entorn `FLORES_TASKS`, que substitueix la llista de direccions. Sense la variable, el harness es comporta com abans. Les tasques de les vuit direccions ja existeixen a lm-eval. Detall a [`../clam/excepcions-harness.md`](../clam/excepcions-harness.md).

## Un error i el que n'hem après

La versió del harness amb què es van fer aquestes tandes (30/09/2026) no puntua les respostes buides: les treu del càlcul. La tasca de lm-eval atura la generació al primer salt de línia, i un model que escriu primer una traça de raonament pot quedar tallat abans de traduir. L'Inkling 2 Mini va ser puntuat sobre 96–172 frases de 400 per direcció, i durant unes hores el vam tenir per primer de la taula (0,8817 cap al català). Sobre les 400 frases fa 0,8652 i queda a mitja taula. El mateix defecte afectava la seva traducció al CLAM de novembre, publicat en aquest repositori, que s'ha corregit (vegeu `../clam/resultats/RESULTATS.md`). Softcatalà ja ho havia arreglat al seu repositori el 14/10/2026.

Per a qui reprodueixi això:

- **Cada direcció del JSON del harness porta `n` (frases puntuades) i `sample_len` (frases demanades). Si no coincideixen, la nota no és comparable.**
- Els guions d'aquesta carpeta desen cada traducció i puntuen sempre les 400 frases; una resposta buida compta com a fallada.
- El harness no desa les traduccions: de les deu execucions de la via del harness només en queden les notes.

## Contingut

- `flores_run_v3.py` — la versió actual del guió del harness (13/12/2026): la mateixa tanda, desant les mostres i revisant els comptadors.
- `flores_run_v1.py`, `flores_trad_v3.py`, `flores_softcatala_v2.py`, `flores_inkling_v1.py`, `flores_raonadors_v2.py` (el de l'Inkling amb el model com a paràmetre; fet servir per al gpt-oss) — els guions, tal com es van executar (les rutes són les de la nostra màquina).
- `resultats/harness/` — JSON del harness per als deu models generals i registre de la tanda.
- `resultats/traductors/<model>/<direcció>.jsonl` — origen, referència i traducció de cada frase; `resultats.json`, notes; `run.log`, registre.
- `resultats/softcatala/` — el mateix per als traductors de Softcatalà.
- `resultats/inkling/` i `resultats/gpt-oss/` — repeticions de l'11/12: per a cada frase, origen, referència, traducció, resposta sencera, traça de raonament, motiu de final i tokens; `prova/`, les proves de 20 frases amb el tall al salt de línia i sense.

## Llicències

Guions, Apache 2.0; textos, CC BY 4.0 (com la resta del repositori). Les frases d'origen i de referència dels fitxers `.jsonl` són de **FLORES-200** (Meta AI), sota **CC BY-SA 4.0**; les traduccions són sortides dels models indicats.
