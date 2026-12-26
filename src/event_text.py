"""Picks the host, world, location and requirements out of an event description that someone typed into Discord.
Only what is written is used: a detail that isn't there is left out, and nothing is shortened."""
import re
LABELS={'host':r'hosts?|hosted by','world':r'world|w','location':r'location|where|meeting point|meet at','needs':r'requirements?|reqs?','when':r'date and time|date ?/ ?time|date|time|when'}
LABEL=re.compile(r'^\W*(?:'+'|'.join(f'(?P<{k}>{v})' for k,v in LABELS.items())+r')\s*(?::\s*(?P<value>.*)|$)',re.I)
HOST=re.compile(r'\b(hosted by|hosting on behalf of)\s+(.+?)(?=[.!?](?:\s|$)|$)',re.I|re.M)
SHOWN={'world':'World','location':'Location','needs':'Requirements'}

def heading(line):return bool(re.match(r'^\W*[A-Z][\w\' ]{2,40}:',line))
def bullet(line):return line.startswith('- ')

def read(text):
    """Returns the short lines for the card, the opening to show when there are none, and the text for Details."""
    lines=text.split('\n');found={};kept=[];n=0
    while n<len(lines):
        m=LABEL.match(lines[n]);block=[lines[n]];n+=1
        if m:
            key=next(k for k in LABELS if m[k]);value=[m['value'].strip()] if m['value'] else []
            # What follows belongs to the label while it is a list, or until a blank line or the next label.
            while n<len(lines):
                line=lines[n]
                if not line:
                    later=next((l for l in lines[n:] if l),'')
                    if (value and not bullet(later)) or not later or LABEL.match(later) or heading(later):break
                elif LABEL.match(line) or (heading(line) and not bullet(line)):break
                elif key!='needs' and value:break
                else:value.append(line)
                block.append(line);n+=1
            if key=='when' and m['value'] is not None:continue
            if value and key!='when':
                found.setdefault(key,join(value))
        kept+=block
    full=re.sub(r'\n{3,}','\n\n','\n'.join(kept)).strip()
    facts=[]
    said=HOST.search(full)
    if said:facts.append(said[0].strip())
    elif 'host' in found:facts.append('Host: '+found['host'])
    facts+=[f'{label}: {found[k]}' for k,label in SHOWN.items() if k in found]
    if facts:return facts,'',full
    start,rest=opening(full)
    return [],start,rest

def join(value):
    out=re.sub(r'^- ','',value[0])
    for v in value[1:]:out+=(' ' if out[-1] in '.,:;!?' or not bullet(v) else ', ')+re.sub(r'^- ','',v)
    return out

def opening(text):
    """The first sentence or two of the text, ending where a sentence ends, and the rest."""
    first=text.split('\n\n')[0]
    ends=[m.end() for m in re.finditer(r'[.!?](?=\s|$)',first)]
    if ends:cut=ends[1] if len(ends)>1 and ends[1]<=240 else ends[0]
    else:cut=len(first) if len(first)<=240 else 0
    return text[:cut].replace('\n',' '),text[cut:].strip()
