from collections import Counter
from identification import classify

def summarize(name, animals):
    predictions=[classify(name,a) for a in animals]
    medals=Counter(m for f,r,m in predictions)
    rarity=Counter(r for f,r,m in predictions)
    finds=Counter((f,r) for f,r,m in predictions if f and r in ('rare','very_rare','super_rare'))
    return medals,rarity,finds

ABBR={'albino':'Alb','melanistic':'Mel','piebald':'Pie','leucistic':'Leu','pseudo albino':'P-Alb','dilute':'Dil','erythristic':'Ery','blonde':'Blnd','dark brown':'D-Brn','light brown':'L-Brn','acromelanistic':'Acro'}
def fur_breakdown(name, animals, bands):
    counts=Counter(); diamonds=Counter()
    for a in animals:
        f,r,m=classify(name,a)
        if f and r in bands:
            counts[f]+=1
            if m=='Diamond': diamonds[f]+=1
    lines=[]; tips=[]
    for f,n in sorted(counts.items()):
        ab=ABBR.get(f.lower().replace('_',' '),f.replace('_',' '))
        d=diamonds[f]
        lines.append(f'{n} {ab}'+(' '+ '◆'*min(d,8)+(f' +{d-8}' if d>8 else '') if d else ''))
        tips.append(f'{f}: {n} ({d} Diamond score)')
    return ('; '.join(lines) or '0','\n'.join(tips))
