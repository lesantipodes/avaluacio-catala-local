import json,re,sys
import language_tool_python as lt
FORA={"TYPOGRAPHY","PUNCTUATION","WHITESPACE","STYLE","CASING","REDUNDANCY","MISC_STYLE"}
tool=lt.LanguageTool("ca"); out=[]
for c in json.load(open('converses_totes.json')):
    for t in c['torns']:
        txt=t['personatge']; ms=[m for m in tool.check(txt) if (m.category or "") not in FORA]
        w=max(1,len(re.findall(r"\S+",txt)))
        out.append({"formula":c['formula'],"cond":c['cond'],"conversa":c['conversa'],"t":t['t'],"words":w,"n":len(ms),"per100":round(100*len(ms)/w,3),
                    "errors":[{"regla":m.rule_id,"cat":m.category,"text":txt[m.offset:m.offset+m.error_length]} for m in ms]})
tool.close(); json.dump(out,open('lt_conversa.json','w'),ensure_ascii=False,indent=0); print(len(out))
