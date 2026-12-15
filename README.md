# PairProbe

[Try the classroom prototype](https://estona815.github.io/pairprobe-constructed-2026/) or open index.html offline. No account or student data is needed.

**Can a recording error look like a decimal misconception?** Open **Teacher setup**, leave the left input at 0.4, change the right to 0.04 and select **Use pair**. Tap **Equal** by mistake. The recorded answer fits a learner reading 4 and 04 as integers. Now answer **0.3** for 0.3 versus 0.03. The two answers conflict. Open **Teacher view**, revisit the first choice and tap **0.4**. Pick **0.56** next, then **Equal** for 0.3 versus 0.30. The revised answers are consistent. A conflict is a reason to check the record and ask for an explanation.

## Why choose the next question?

Suppose you always ask about 0.1 versus 0.10. A learner comparing the digit strings as integers picks 0.10. So does a learner choosing the longer string. Even an accurate answer cannot distinguish these two rules. Asking about 0.3 versus 0.03 separates them. One predicts a tie and the other picks 0.03.

### Synthetic replay

| Check on the same 18,326 misleading records | Conflicts flagged | Missed |
| --- | ---: | ---: |
| Best single fixed pair, including 0.1 versus 0.10 | 14,326 | 4,000 |
| One fresh pair chosen for the surviving rule | 18,326 | 0 |

The fixed method gets to see the whole test set before choosing. It may repeat a question. Of 2,000 ordered pairs, 38 tie for best. A teacher can use the same adaptive questions on paper. The software keeps track of the answers and which follow-ups to discard after a correction.

**What counts as a record?** Combine ten one-digit endings with one hundred two-digit endings in both orders. For each opening and each of four stable rules, replay the app with accurate taps. This gives 8,000 clean runs. At each initial decision along each clean route, substitute either of the two other taps once. Follow the changed route honestly from there. Exclude "unsure" from this experiment. Of 29,868 altered runs, 11,542 already match no rule. The remaining 18,326 fit the wrong rule and form the comparison above.

| Simulated rule ↓ / recorded pattern → | Place value | Longer | Integer | Shorter |
| --- | ---: | ---: | ---: | ---: |
| Place value | 0 | 1,190 | 2,000 | 2,000 |
| Longer | 1,908 | 0 | 2,000 | 1,100 |
| Integer | 2,000 | 2,000 | 0 | 1,190 |
| Shorter | 2,000 | 110 | 828 | 0 |

For 0.1 versus 0.10 the two off-diagonal cells between Longer and Integer account for all 4,000 misses. The adaptive pair isolates a single rule by construction. The comparison assumes a stable rule and an accurate last tap. A second error, guessing or switching strategies can invalidate it. These counts describe enumerated cases. No students participated and no learning gain or classroom error rate was measured.

## Reproduce from source

With Python 3.10 or newer, run these commands from the downloaded project folder in a fresh virtual environment. Package and browser installation need internet access. The replay uses an offline Chromium tab.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 -B reproduce.py
```

The script runs the question-selection code in index.html, independently checks each answer using exact fractions, sends the final reference answer through the app's button and reads its verdict. It scores all fixed pairs from the printed confusion matrix. It stops on disagreement with the reported counts. No files are written by the study.

The [decimal comparison research by Steinle and Stacey](https://www2.merga.net.au/documents/RP_Steinle_Stacey_1998.pdf) inspired the activity. These four simplified rules are teaching examples. OpenAI Codex assisted with the design, implementation, synthetic evaluation and writing.
