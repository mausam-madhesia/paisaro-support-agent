"""Intent router: TF-IDF (word+char) logistic regression trained on Banking77 train (real queries).
Decision layer: escalate to a human if (a) top intent maps to HUMAN, or (b) total probability on
HUMAN intents >= tau_h, or (c) top-intent confidence < tau_c. Thresholds tuned on out-of-fold
train predictions only."""
import sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, 'src')
from policy import action_for, HUMAN
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline, make_union
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict, StratifiedKFold

def build():
    vec = make_union(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                     TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), sublinear_tf=True, min_df=2))
    return make_pipeline(vec, LogisticRegression(C=20, max_iter=3000))

def decide(P, classes, tau_h, tau_c):
    hmask = np.array([c in HUMAN for c in classes])
    top = P.argmax(1); conf = P.max(1); hmass = P[:, hmask].sum(1)
    route = []
    for k in range(len(P)):
        a = action_for(classes[top[k]])
        if a == 'HUMAN' or hmass[k] >= tau_h: route.append('HUMAN')
        elif conf[k] < tau_c: route.append('HUMAN_LOWCONF')
        else: route.append(a)
    return np.array(route), conf, hmass

def score(route, gold_actions):
    r = np.where(route == 'HUMAN_LOWCONF', 'HUMAN', route); g = np.asarray(gold_actions)
    gh = g == 'HUMAN'
    return dict(n=len(g), human_recall=(r[gh] == 'HUMAN').mean(), human_missed=int((r[gh] != 'HUMAN').sum()),
                containment=(r[~gh] != 'HUMAN').mean(), action_acc=(r == g).mean(),
                bot_kept_but_wrong_action=int(((r != 'HUMAN') & (r != g)).sum()))

if __name__ == '__main__':
    tr = pd.read_csv('data/train.csv'); te = pd.read_csv('data/test.csv')
    clf = build()
    skf = StratifiedKFold(5, shuffle=True, random_state=42)
    oof = cross_val_predict(clf, tr.text, tr.category, cv=skf, method='predict_proba', n_jobs=5)
    clf.fit(tr.text, tr.category); classes = list(clf.classes_)
    np.save('results/oof_probs.npy', oof)
    ga_tr = tr.category.map(action_for).values
    grid = []
    for tau_h in [1.01, .5, .4, .3, .25, .2, .15, .1]:
        for tau_c in [0, .2, .3, .4, .5]:
            s = score(decide(oof, classes, tau_h, tau_c)[0], ga_tr); s.update(tau_h=tau_h, tau_c=tau_c); grid.append(s)
    g = pd.DataFrame(grid); g.to_csv('results/router_threshold_grid_oof.csv', index=False)
    print(g.round(4).to_string())
    # Rule (product decision): require HUMAN recall >= 99% on OOF, then maximise containment.
    ok = g[g.human_recall >= .99].sort_values('containment', ascending=False)
    best = ok.iloc[0]; print('\nCHOSEN on OOF:', best.to_dict())
    pickle.dump({'clf': clf, 'tau_h': best.tau_h, 'tau_c': best.tau_c}, open('results/router.pkl', 'wb'))
    P = clf.predict_proba(te.text); ga_te = te.category.map(action_for).values
    out = {}
    for name, (th, tc) in {'top1_only': (1.01, 0), 'chosen': (best.tau_h, best.tau_c)}.items():
        out[name] = score(decide(P, classes, th, tc)[0], ga_te); out[name].update(tau_h=th, tau_c=tc)
    out['intent_acc_test'] = float((np.array(classes)[P.argmax(1)] == te.category.values).mean())
    json.dump(out, open('results/router_test.json', 'w'), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
