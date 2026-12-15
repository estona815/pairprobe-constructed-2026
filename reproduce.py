"""Replay the synthetic one-slip comparison against the adjacent browser app."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O to keep consistency checks enabled.")

@lru_cache(None)
def predictions(a, b):
    """Independent reference. Retain typed zeros when comparing lengths."""
    def compare(x, y):
        return 'L' if x > y else 'R' if x < y else 'E'
    return (compare(Fraction('0.'+a), Fraction('0.'+b)),
            compare(len(a), len(b)), compare(int(a), int(b)),
            compare(len(b), len(a)))

pairs = [(str(i), f'{j:02d}') for i in range(10) for j in range(100)]
pairs += [(b, a) for a, b in pairs]
reference = {'/'.join(q):predictions(*q) for q in pairs}
confusions = Counter()
counts = Counter()
# Run the app's question selection and follow-up handler in an offline tab.
# Use the model's honest answer again after exactly one altered response.
replay = """([batch, reference]) => {
  const rows = [];
  function run(q, model, slip=-1, replacement=null) {
    start(q);
    const route = [];
    while (!document.getElementById('ask').hidden) {
      if (route.length >= cards.length) throw Error('Repeated question');
      const honest = predict(id, model);
      const tap = route.length === slip ? replacement : honest;
      route.push([cards[id], honest, tap]);
      choose(tap);
    }
    const check = probe;
    let verdict = '';
    if (check) {
      replacement = reference[check.join('/')][model];
      document.getElementById('p'+replacement).click();
      verdict = document.getElementById('verdict').textContent.split('.')[0];
    }
    rows.push([model, slip, route, left, check, replacement, verdict]);
    return route;
  }
  for (const pair of batch) for (let k=0; k<4; k++) {
    run(pair,k).forEach(([,honest],i)=>{
      for (const tap of 'LRE') if (tap !== honest) run(pair,k,i,tap);
    });
  }
  return rows;
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(offline=True)
    page.goto(Path(__file__).with_name('index.html').resolve().as_uri())
    for offset in range(0,len(pairs),50):
        batch = pairs[offset:offset+50]
        for model, slip, route, remaining, check, tap, verdict in page.evaluate(replay,[batch,reference]):
            assert route and slip < len(route)
            for i,(q,honest,answer) in enumerate(route):
                assert predictions(*q)[model] == honest
                assert (answer != honest) == (i == slip)
            compatible = [k for k in range(4)
                          if all(predictions(*q)[k]==ans for q,_,ans in route)]
            assert remaining == compatible
            if not compatible:
                assert slip >= 0 and check is None
                counts['no match'] += 1
                continue
            inferred, = compatible
            assert (model == inferred) == (slip < 0)
            assert check and all(set(check)!=set(q) for q,_,_ in route)
            assert tap == predictions(*check)[model]
            if slip < 0:
                assert verdict == 'Consistent so far'
                counts['clean'] += 1
            else:
                confusions[model,inferred] += 1
                assert verdict in ('Answers conflict','Consistent so far')
                counts['adaptive flags'] += int(verdict=='Answers conflict')
        if (offset+50)%500 == 0:
            print(offset+50, 'opening pairs replayed', flush=True)
    browser.close()

# Only the true and inferred rules determine the fixed question's result.
# Score every ordered pair on the same confusion matrix, allowing repeats.
def caught(pair):
    values = predictions(*pair)
    return sum(n for (true, inferred),n in confusions.items()
               if values[true] != values[inferred])

scores = {q:caught(q) for q in pairs}
best = max(scores.values())
misleading = sum(confusions.values())
print('Clean / no match / misleading:', counts['clean'], counts['no match'], misleading)
print('True rule by inferred rule. Order: place, longer, integer, shorter')
for i in range(4):
    print([confusions[i,j] for j in range(4)])
print('Best fixed:', best,'of',misleading,'| ties:',sum(s==best for s in scores.values()))
print('Adaptive:',counts['adaptive flags'],'of',misleading)
assert len(scores)==2000 and scores['1','10']==best==14326
assert counts['clean']==8000 and counts['no match']==11542
assert misleading==counts['adaptive flags']==18326
