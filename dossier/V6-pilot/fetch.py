import time
import json,urllib.request as u,urllib.parse as q
for repo,label in [('pytest-dev/pytest','type: bug'),('pypa/pip','type: bug'),('scikit-learn/scikit-learn','Bug')]:
    if __import__('os').path.exists(repo.split('/')[1]+'.json'): continue
    out=[];url=f'https://api.github.com/repos/{repo}/issues?'+q.urlencode({'labels':label,'state':'all','per_page':100,'sort':'created','direction':'desc'})
    for _ in range(8):
        for t in range(100):
            try:
                with u.urlopen(url) as r: j=json.load(r);link=r.headers.get('Link','')
                break
            except u.HTTPError as e: print('limit',flush=True); time.sleep(20)
        else: raise SystemExit('rate limited at '+repo)
        out+=[{k:i.get(k) for k in('number','title','body','created_at','closed_at','state','state_reason')} for i in j if 'pull_request' not in i]
        n=[p for p in link.split(',') if 'rel="next"' in p]
        if not n or len(out)>=300: break
        url=n[0].split('<')[1].split('>')[0]
    json.dump(out,open(repo.split('/')[1]+'.json','w'));print(repo,len(out),out[-1]['created_at'][:10],out[0]['created_at'][:10])
