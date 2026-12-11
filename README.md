# Avaluació de LLMs en català sobre maquinari local

Mesures de models de llenguatge de pesos oberts **en català**, executades íntegrament en una màquina local de memòria unificada (AMD Ryzen AI Max+ 395, 128 GB, llama.cpp/Vulkan). Projecte de [les antípodes](https://lesantipodes.com), nascut dins del muntatge escènic *Pensament expandit*.

*Open-weight LLM evaluation in Catalan, run entirely on a 128 GB unified-memory local machine. Main parts: (1) results from [Softcatalà's open evaluation harness](https://github.com/Softcatala/ai-eval-catalan) for models their published table does not yet cover, and (2) an original oral-Catalan benchmark built around a stage character, published so anyone can reproduce it with their own models.*

## Què hi ha aquí

**[`clam/`](clam/)** — Resultats de les tasques d'avaluació de Softcatalà (STS-ca, CatCoLA, CLUB, CaSum, FLORES, IFEval-ca, Mantinc) per a models que la seva taula publicada no cobreix — **gpt-oss-120b, Qwen3.6-35B-A3B, Qwen4-35B-A3B, Mistral Small 4, Gemma 4 31B, Apertus-8B i Apertus v1.5 8B, ALIA-40b (2601, 2605 i 2606) i Inkling 2 Mini** — més quatre re-execucions de calibratge (Muse Glimmer 30B, Qwen3.8-27B, Gemma 4 26B, Qwen3.5-4B) que permeten comparar amb rigor les condicions d'aquest maquinari amb les seves. Tot generat amb el seu harness de codi obert, sense modificar-ne cap mètrica. Les condicions (quantitzacions, maquinari, `--reasoning off`) estan documentades al README de la carpeta: **els números d'aquí i els de la taula de Softcatalà no s'han de barrejar sense llegir-lo**.

**[`flores/`](flores/)** — FLORES ampliat (desembre 2026): traducció entre el català i l'alemany, el francès, l'italià i el portuguès, que el CLAM no mesura, per a deu models generals, sis traductors especialitzats (SalamandraTA, TranslateGemma, la família Index-Translate, EuroLLM) i els traductors de producció de Softcatalà com a línia de base. Amb totes les traduccions dels guions propis, i amb el relat d'un error de mesura que vam publicar i hem corregit.

**[`conversa/`](conversa/)** — Prova de conversa (desembre 2026): sis torns encadenats amb el personatge del banc, per triar la veu d'un diàleg en directe. Guions, rúbrica i resultats; no les converses.

**[`comprova_resultats.py`](comprova_resultats.py)** — Revisa que cada nota publicada s'hagi calculat sobre totes les mostres.

**[`banc-oralitat/`](banc-oralitat/)** — Un benchmark original i complementari: mesura el català **oral i de personatge** que les tasques estandarditzades no toquen. Un personatge sintètic (la Felícia) amb system prompt congelat, 12 preguntes amb 6 paranys (canvi de llengua, manteniment de rol, supremacisme, confabulació, frontera de manlleus, registre de carrer), 5 mostres per pregunta, subproves de plasticitat de caràcter i de dialecte (lleidatà, valencià, rossellonès, mallorquí), rúbrica ancorada de 5 dimensions amb puntuació a cegues i verificació web de les afirmacions factuals. Hi ha el protocol sencer, els system prompts, l'script d'execució i les eines de puntuació: reproduïble amb qualsevol model servit per llama.cpp.

## Agraïments

Aquest projecte existeix gràcies a la feina oberta de **[Softcatalà](https://www.softcatala.org/ia-local/models-en-catala/)** — l'avaluació sistemàtica de models en català més seriosa que hi ha, amb codi i dades públics — i de l'ecosistema que fa possible executar tot això a casa: [llama.cpp](https://github.com/ggml-org/llama.cpp), les quantitzacions d'[Unsloth](https://huggingface.co/unsloth), i els equips que publiquen pesos oberts.

## Llicències

- **Codi i scripts**: [Apache 2.0](LICENSE).
- **Textos** (protocols, rúbriques, documentació): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ca).
- Els conjunts de dades dels benchmarks CLAM pertanyen als seus autors respectius (vegeu el repositori de Softcatalà).

## Qui

[les antípodes](https://lesantipodes.com) · contacte: hola@lesantipodes.com. El sistema es publica; els continguts de l'espectacle, no.
