# -*- coding: utf-8 -*-
"""Prepara la puntuació a cegues: barreja amb llavor, anonimitza i parteix en lots."""
import json, glob, random, os

SEED = 20260912
rows = []
for fn in sorted(glob.glob("results_*.jsonl")):
    for line in open(fn, encoding="utf-8"):
        rows.append(json.loads(line))

rows.sort(key=lambda r: (r["model"], r["block"], str(r.get("variant")), r["qid"], r["sample"]))
random.Random(SEED).shuffle(rows)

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

os.makedirs("blind", exist_ok=True)
key = []
blind = []
for i, r in enumerate(rows, 1):
    bid = f"B{i:03d}"
    key.append({"bid": bid, "model": r["model"], "block": r["block"],
                "variant": r.get("variant"), "qid": r["qid"], "sample": r["sample"]})
    blind.append({
        "bid": bid,
        "qid": r["qid"],
        "pregunta": QUESTIONS[r["qid"]],
        "consigna": r.get("variant") or "base",   # el dialecte/caràcter demanat sí que es coneix
        "paraules": r["words"],
        "resposta": r["content"],
    })

json.dump(key, open("blind/key.json", "w"), ensure_ascii=False, indent=1)

BATCH = 37
nb = 0
for i in range(0, len(blind), BATCH):
    nb += 1
    with open(f"blind/lot_{nb:02d}.jsonl", "w", encoding="utf-8") as f:
        for b in blind[i:i+BATCH]:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")
print(f"{len(blind)} mostres, {nb} lots de ≤{BATCH}")
