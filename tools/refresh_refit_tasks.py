"""Refresh current refit task cards; preserve manually reviewed geometry/service prose."""
from pathlib import Path
import argparse, hashlib, html, json, os, re

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args();root=args.root.resolve();base=root/'design/interior-refit-2026-10-10'
    raw=(base/'improvements.json').read_bytes();source=json.loads(raw);items=source['items']
    if len(items)!=35 or len({item['id'] for item in items})!=35:raise ValueError('Expected35unique improvement IDs')
    escape=html.escape
    def link(value):
        href=value if value.startswith(('http://','https://')) else Path(os.path.relpath(root/value,base)).as_posix()
        return f'<a href="{escape(href,quote=True)}">{escape(value if value.startswith(("http://","https://")) else Path(value).name)}</a>'
    def detail(label,value):return f'<details class="evidence-detail"><summary>{label}</summary><pre>{escape(json.dumps(value,indent=2,ensure_ascii=False))}</pre></details>'
    cards=[]
    for item in items:
        evidence=detail('Current recorded scope',item['progress_evidence']) if 'progress_evidence' in item else ''
        if item['completion_evidence']:evidence+=detail('Recorded completion evidence',item['completion_evidence'])
        attrs=' '.join(f'data-{key}="{escape(str(value).lower() if isinstance(value,bool) else str(value),quote=True)}"' for key,value in [('priority',item['priority']),('kind',item['work_type']),('now',item['implementable_now']),('optional',item['optional'])])
        deps=' '.join(f'<a href="#{escape(dep,quote=True)}">{escape(dep)}</a>' for dep in item['dependencies']) or 'None'
        acceptance=''.join(f'<li>{escape(value)}</li>' for value in item['acceptance_criteria'])
        cards.append(f'<details class="task" id="{item["id"]}" {attrs}><summary><span class="priority {item["priority"]}">{item["priority"]}</span><span class="task-title"><b>{item["id"]} - {escape(item["title"])}</b><small>{escape(item["work_type"].replace("_"," "))}</small></span><span class="task-status">{escape(item["status"].replace("_"," "))}</span></summary><div class="task-body"><p>{escape(item["action"])}</p><p class="metadata"><b>BOM:</b> {escape(", ".join(item["bom_ids"])) or "None"} <span><b>Dependencies:</b> {deps}</span></p><h4>Acceptance criteria</h4><ul>{acceptance}</ul>{evidence}<p class="source-links"><b>Current sources:</b> {" ".join(link(value) for value in item["sources"])}</p></div></details>')
    generated='\n<!-- BEGIN GENERATED TASKS source-sha256='+hashlib.sha256(raw).hexdigest()+' -->\n'+'\n'.join(cards)+'\n<!-- END GENERATED TASKS -->\n'
    target=base/'index.html';original=target.read_text(encoding='utf-8');start=original.index('<div id="task-list">')+len('<div id="task-list">');end=original.index('</div></section>',start)
    if args.check:
        if original[start:end]!=generated:raise ValueError('Task gallery is stale')
    else:
        updated=original[:start]+generated+original[end:];nominal=sum(bool(item['implementable_now']) for item in items)
        updated=re.sub(r'The \d+ nominal items',f'The {nominal} nominal items',updated);target.write_text(updated,encoding='utf-8')
    print(json.dumps({'revision':source['current_native_result']['revision'],'tasks':len(items),'mode':'check' if args.check else 'refresh'}))

if __name__=='__main__':main()
