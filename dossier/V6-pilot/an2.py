import json,re,itertools,datetime as dt,numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import roc_auc_score
T=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
# критерий задан до запуска: AUC>=0.75 и точность верхних k пар>=0.5
for n in ['pytest','pip','scikit-learn']:
    P=json.load(open(f'pr_{n}.json'));I={};G=[]
    for p in P:
        g=[i for i in p['closingIssuesReferences']['nodes'] if any('bug' in l['name'].lower() for l in i['labels']['nodes'])]
        for i in g:I[i['number']]=i
        if 2<=len(g)<=10:G.append([i['number'] for i in g])
    ids=list(I);k={x:j for j,x in enumerate(ids)}
    pos={tuple(sorted((k[a],k[b]))) for g in G for a,b in itertools.combinations(g,2) if a!=b}
    txt=[I[x]['title']+' '+re.sub(r'<!--.*?-->','',I[x]['body'] or '',flags=re.S) for x in ids]
    X=TfidfVectorizer(max_df=.2,min_df=2,stop_words='english',sublinear_tf=True).fit_transform(txt);S=(X@X.T).toarray()
    F=[{p.replace('\\','/').split('site-packages/')[-1] for p in re.findall(r'[\w/\\]+\.py',t) if '/' in p or '\\' in p} for t in txt]
    d=[T(I[x]['createdAt']) for x in ids]
    pairs=[(a,b) for a,b in itertools.combinations(range(len(ids)),2) if (a,b) in pos or abs((d[a]-d[b]).days)<=365]
    y=np.array([p in pos for p in pairs])
    sA=np.array([S[a,b] for a,b in pairs])
    sB=np.array([len(F[a]&F[b])/len(F[a]|F[b]) if F[a]|F[b] else 0 for a,b in pairs])
    def rep(s,m):
        yy,ss=y[m],s[m];K=int(yy.sum())
        return round(float(roc_auc_score(yy,ss)),2), round(float(yy[np.argsort(-ss,kind='stable')[:K]].mean()),3)
    all_=np.ones(len(y),bool);nod=sA<.5
    print(n,'bugs',len(ids),'groups',len(G),'pos',int(y.sum()),'base',round(float(y.mean()),5),'text',rep(sA,all_),'paths',rep(sB,all_),'text_nodup',rep(sA,nod),'pos_nodup',int(y[nod].sum()))
