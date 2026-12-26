import json,re,itertools,collections,datetime as dt
from sklearn.feature_extraction.text import TfidfVectorizer
T=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')) if s else None
for n in ['pytest','pip','scikit-learn']:
    I=json.load(open(n+'.json'));N=len(I)
    body=[re.sub(r'<!--.*?-->|^#+ .*$|- \[.\].*$','',i['body'] or '',flags=re.S if False else re.M) for i in I]
    X=TfidfVectorizer(max_df=.2,min_df=2,stop_words='english',sublinear_tf=True).fit_transform([i['title']+' '+b for i,b in zip(I,body)])
    S=(X@X.T).toarray()
    P=[set(re.findall(r'[\w/\\]+\.py',b)) for b in body]
    P=[{re.split(r'(?:site-packages|src)[/\\]|[/\\](?=(?:_pytest|pip|sklearn)[/\\])',p)[-1].replace('\\','/') for p in s if '/' in p or '\\' in p} for s in P]
    df=collections.Counter(p for s in P for p in s);P=[{p for p in s if df[p]<=.05*N} for s in P]
    pairs=list(itertools.combinations(range(N),2))
    A={(a,b) for a,b in pairs if S[a,b]>=.25};B={(a,b) for a,b in pairs if P[a]&P[b]}
    num={i['number']:k for k,i in enumerate(I)}
    M={tuple(sorted((k,num[int(x)]))) for k,b in enumerate(body) for x in re.findall(r'(?:#|/issues/)(\d+)',b) if int(x) in num and num[int(x)]!=k}
    tot=len(pairs);po=1-len(A^B)/tot;pa,pb=len(A)/tot,len(B)/tot;pe=pa*pb+(1-pa)*(1-pb)
    def co(s):
        v=[abs((T(I[a]['closed_at'])-T(I[b]['closed_at'])).total_seconds())<3600 for a,b in s if I[a]['closed_at'] and I[b]['closed_at']]
        return (sum(v),len(v),round(100*sum(v)/len(v),2) if v else None)
    print(n,'N',N,'A',len(A),'B',len(B),'both',len(A&B),'kappa',round((po-pe)/(1-pe),3),'M',len(M),'M∩A',len(M&A),'M∩B',len(M&B),'with_paths',sum(map(bool,P)))
    print('  coclose A',co(A),'B',co(B),'all',co(pairs))
