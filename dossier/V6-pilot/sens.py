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
    df=collections.Counter(p for s in P for p in s);RAW=P;P=[{p for p in s if df[p]<=.05*N} for s in P]
    pairs=list(itertools.combinations(range(N),2))
    A={(a,b) for a,b in pairs if S[a,b]>=.25};B={(a,b) for a,b in pairs if P[a]&P[b]}
    best=[]
    for th in [.15,.2,.25,.3,.35,.4]:
        for q in [.02,.05,.1,.2]:
            A={(a,b) for a,b in pairs if S[a,b]>=th}
            P2=[{p for p in re_s if df[p]<=q*N} for re_s in RAW]
            B={(a,b) for a,b in pairs if P2[a]&P2[b]}
            t=len(pairs);po=1-len(A^B)/t;pa,pb=len(A)/t,len(B)/t;pe=pa*pb+(1-pa)*(1-pb)
            best.append((round((po-pe)/(1-pe),3),th,q))
    print(n,'min',min(best),'max',max(best))
