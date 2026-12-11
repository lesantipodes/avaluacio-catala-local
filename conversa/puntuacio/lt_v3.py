import json,re
import language_tool_python as lt
FORA={"TYPOGRAPHY","PUNCTUATION","WHITESPACE","STYLE","CASING","REDUNDANCY","MISC_STYLE"}
tool=lt.LanguageTool("ca"); out=[]
def mesura(fo,cond,c,t,txt):
    ms=[m for m in tool.check(txt) if (m.category or "") not in FORA]; w=max(1,len(re.findall(r"\S+",txt)))
    out.append({"formula":fo,"cond":cond,"conversa":c,"t":t,"words":w,"n":len(ms),"nd":sum(1 for m in ms if 'DIACRIT' not in (m.rule_id or '') and 'DIACRIT' not in (m.category or ''))})
for c in json.load(open('converses_v3.json')):
    if c['cond'].startswith('control'): continue
    for t in c['torns']: mesura(c['formula'],c['cond'],c['conversa'],t['t'],t['personatge'])
for l in open('/mnt/user-data/uploads/felicia/banc/prova_conversa_20261209_v3/conversa_F10-corrector-qwen3.8-raonament.jsonl'):
    r=json.loads(l)
    if r['content']:
        mesura('F10-cadena-qwen4-qwen3.8-raonament','unica',r['conversa'],r['torn'],r['content'])
        mesura('F5-original-dels-24-torns-de-F10','unica',r['conversa'],r['torn'],r['original'])
tool.close(); json.dump(out,open('lt_v3.json','w'),ensure_ascii=False,indent=0); print(len(out))
