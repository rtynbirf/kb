import os,json,time,urllib.request as u
Q='query($o:String!,$n:String!,$c:String){repository(owner:$o,name:$n){pullRequests(states:MERGED,first:50,after:$c,orderBy:{field:CREATED_AT,direction:DESC}){pageInfo{hasNextPage endCursor} nodes{number mergedAt closingIssuesReferences(first:20){nodes{number title body createdAt labels(first:20){nodes{name}}}}}}}}'
for o,n in [('pytest-dev','pytest'),('pypa','pip'),('scikit-learn','scikit-learn')]:
    f=f'pr_{n}.json'
    if os.path.exists(f): continue
    out=[];c=None;start=time.time()
    for page in range(80):
        req=u.Request('https://api.github.com/graphql',data=json.dumps({'query':Q,'variables':{'o':o,'n':n,'c':c}}).encode(),headers={'Authorization':'Bearer '+os.environ['T']})
        for t in range(3):
            try: j=json.load(u.urlopen(req,timeout=60));break
            except Exception as e: err=str(e);time.sleep(5)
        else: print(n,err);break
        if 'data' not in j or not j['data']: print(n,j.get('errors') or j.get('message'));break
        d=j['data']['repository']['pullRequests'];out+=d['nodes']
        if not d['pageInfo']['hasNextPage'] or time.time()-start>85: break
        c=d['pageInfo']['endCursor']
    json.dump(out,open(f,'w'));print(n,len(out),out[-1]['mergedAt'][:10] if out else None)
