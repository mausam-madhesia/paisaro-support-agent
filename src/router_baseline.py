import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'src')
from policy import action_for
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline, make_union
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
tr=pd.read_csv('data/train.csv'); te=pd.read_csv('data/test.csv')
vec=make_union(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,min_df=1),
               TfidfVectorizer(analyzer='char_wb',ngram_range=(2,5),sublinear_tf=True,min_df=2))
clf=make_pipeline(vec, LogisticRegression(C=20,max_iter=3000))
clf.fit(tr.text, tr.category)
P=clf.predict_proba(te.text); classes=clf.classes_
pred=classes[P.argmax(1)]
acc=accuracy_score(te.category,pred); f1=f1_score(te.category,pred,average='macro')
ya=te.category.map(action_for); pa=pd.Series(pred).map(action_for)
act_acc=(ya.values==pa.values).mean()
miss=((ya.values=='HUMAN')&(pa.values!='HUMAN')).sum()
print(f"TF-IDF+LR intent acc {acc:.4f} macroF1 {f1:.4f} action acc {act_acc:.4f} HUMAN cases kept by bot {miss}/{(ya=='HUMAN').sum()}")
np.save('results/tfidf_probs.npy',P); json.dump(list(classes),open('results/classes.json','w'))
