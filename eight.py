"""Check the eight-card worksheet offline with Python 3 and Playwright Chromium.

Each simulated record follows one fixed script, with at most one omission
and one different tap on a remaining card. No student records are used.
Created with OpenAI Codex.
"""
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from playwright.sync_api import sync_playwright

CARDS = ("3 30", "3 03", "7 07", "5 50", "7 70", "5 05", "4 40", "4 04")
RULES = ("Place value", "More digits", "Whole numbers", "Fewer digits", "Reverse digits")


def scores(s):
    # Preserve leading/trailing zeroes when comparing lengths or reversing.
    return Fraction("0." + s), len(s), int(s), -len(s), int(s[::-1])


def predictions(card):
    left, right = map(scores, card.split())
    return tuple(0 if x > y else 1 if x < y else 2 for x, y in zip(left, right))


SCRIPTS = dict(zip(RULES, zip(*(predictions(card) for card in CARDS))))


def records(script):
    for skip in [None, *range(8)]:
        row = list(script)
        if skip is not None:
            row[skip] = 3
        yield row
        for i, answer in enumerate(script):
            if i != skip:
                for tap in range(3):
                    if tap != answer:
                        yield row[:i] + [tap] + row[i + 1:]


def fits(row):
    out = {}
    for name, script in SCRIPTS.items():
        errors = [i + 1 for i, x in enumerate(row) if x != 3 and x != script[i]]
        if len(errors) <= 1:
            out[name] = errors[0] if errors else 0
    return out


def check():
    if not __debug__:
        raise RuntimeError("Run without -O to keep all checks enabled.")
    distance = min(sum(a != b for a, b in zip(u, v))
                   for u, v in combinations(SCRIPTS.values(), 2))
    assert distance == 4
    rows = [(name, row) for name, script in SCRIPTS.items() for row in records(script)]
    assert len(rows) == len({tuple(row) for _, row in rows}) == 685
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(offline=True)
        page.goto(Path(__file__).with_name("cards.html").as_uri() + "#fixed")
        options = page.locator("#fixedGrid select").evaluate_all(
            "fields => fields.map(s => Array.from(s.options, o => o.text))")
        assert options == [["0." + n for n in c.split()] + ["Equal", "Missing"] for c in CARDS]
        reports = page.evaluate("""rows => rows.map(row => {
            const fields = Array.from(document.querySelectorAll('#fixedGrid select'));
            fields.forEach((s,i) => s.selectedIndex = row[i]);
            fields[7].dispatchEvent(new Event('change', {bubbles:true}));
            return [fields.map(s => s.selectedIndex),
                    Array.from(document.querySelectorAll('#fixedResult p'), p => p.innerText)];
        })""", [r for _, r in rows])
        browser.close()
    assert len(reports) == len(rows)
    ambiguous = 0
    for (name, row), (actual, lines) in zip(rows, reports):
        assert actual == row
        expected = []
        for n in (7, 8):
            candidates = fits(row[:n])
            if n == 7:
                ambiguous += len(candidates) > 1
            else:
                assert list(candidates) == [name]
            expected.append(f"First {n} · " + " or ".join(candidates)
                            + f" · {row[:n].count(3)} missing")
            for rule, card in candidates.items():
                if card:
                    i = card - 1
                    recorded = options[i][row[i]]
                    predicted = options[i][SCRIPTS[rule][i]]
                    expected.append(f"{rule} differs on card {card} only. "
                                    f"Recorded {recorded}, predicted {predicted}.")
                else:
                    expected.append(f"{rule} agrees with every recorded answer.")
        assert lines == expected, (row, lines, expected)
    print("Minimum differences between scripts:", distance)
    print("Full simulated records with an ambiguous seven-card prefix:", ambiguous, "of", len(rows))
    print("Unique intended script after eight cards:", len(rows), "of", len(rows))
    print("All displayed explanations and unchanged inputs verified.")


if __name__ == "__main__":
    check()
