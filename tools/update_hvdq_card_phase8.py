"""Update the hack-verifiable-dq card for Phase 8, and give it the write-up it never had.

The card was added at 3396510 when the project's last phase was blocked: a policy
trained on the clean corpus scored 8 of 450, so the cost of a defect could not be
measured against that floor. Phase 8 moved the question to a public corpus with
headroom and answered it. Three things change here:

  * the stats row, which still said "5 of 7" negative findings and carried the
    8-of-450 floor as the reason the cost was unmeasurable;
  * the dead `details` array, whose last entry says the phase is "written up as
    blocked rather than answered" -- never rendered (nothing reads p.details), but
    it ships in the file and it is now false;
  * PORTFOLIO_ORIGINAL, which has no `hvdq` key at all. Every other card has one.
    Without it the card's "Full write-up" heading renders above nothing.

index.html is a self-unpacking bundle. Two of its <script> blocks carry data: a
manifest of gzip+base64 modules, and the page itself as a JSON string. Both sit
INSIDE script elements, so every "</" in them is escaped as "<\\u002F" -- a literal
</script> would end the element early and the loader would read truncated data.
Re-serialising either block with json.dumps loses that and breaks the page, so this
splices in pre-escaped text and leaves the rest of each line byte for byte as it was.
"""

import base64
import gzip
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

# --- the card's stats row -------------------------------------------------
# was: 5 of 7 negative | 0.663/0.663 | 15-100% | 8 of 450 (cost not measurable)
OLD_STATS = (
    "stats:[{v:'5 of 7',l:'findings that are negative results'},"
    "{v:'0.663 / 0.663',l:'recall and matched baseline for the highest-recall check, "
    "identical at every rate'},{v:'15 to 100%',l:'range hidden inside a single 61% "
    "corpus-wide quality score, once broken out by recipe'},{v:'8 of 450',"
    "l:'success of a policy trained on the clean corpus, which is why the cost of a "
    "defect was not measurable'}],"
)
NEW_STATS = (
    "stats:[{v:'7 of 8',l:'findings that are negative results'},"
    "{v:'0.663 / 0.663',l:'recall and matched baseline for the highest-recall check, "
    "identical at every rate'},{v:'15 to 100%',l:'range hidden inside a single 61% "
    "corpus-wide quality score, once broken out by recipe'},"
    "{v:'\\u22120.136',l:'task coverage a trained robot policy loses per unit defect "
    "rate, 95% CI [\\u22120.233, \\u22120.038]'}],"
)

# --- a `details` entry that counts the negative findings ------------------
OLD_COUNT = (
    "That one comparison is what turns five of the seven findings negative, and it is "
    "the easiest thing to leave out."
)
NEW_COUNT = (
    "That one comparison is what turns seven of the eight findings negative, and it is "
    "the easiest thing to leave out."
)

# --- the last `details` entry --------------------------------------------
OLD_DETAIL = (
    '"The last phase asked what a defect actually costs a trained robot policy. It is '
    "not answerable on this corpus: a policy trained on the clean version scores 8 of "
    "450, against a scripted expert at 92 to 100%. Reporting the cost of a defect "
    "against that floor would be reporting noise, so the phase is written up as blocked "
    'rather than answered."'
)
NEW_DETAIL = (
    '"The question that started this -- what does a defect actually cost a trained robot '
    "policy -- needed a corpus with room to fall. The first attempt had none: the clean "
    "policy scored 8 of 450. Moved to PushT and a graded endpoint, eight policies trained "
    "across four defect rates put a number on it. A 0.5 s action/observation desync costs "
    "0.136 of task coverage per unit of defect rate, and at a realistic 10% rate that cost "
    'is smaller than the gap between two training seeds."'
)

# --- the full write-up, which this card never had -------------------------
PROSE = [
    "Teams training robots and video models buy recorded human activity with annotations: "
    "a list of steps and when each one happens. Those annotations can be wrong in ways "
    "that leave the video looking fine -- every timestamp two seconds late, one step's "
    "bounds drifting, a clip quietly duplicated. You cannot test the checks meant to catch "
    "this on a real delivery, because you do not know which recordings are broken. So I "
    "broke 384 real egocentric cooking recordings on purpose, at known rates and known "
    "places, and scored the usual checks against the damage. Four defect types, four "
    "injection rates, five seeds.",

    "Every score is compared against its matched baseline: what the same check flagged on "
    "those same recordings before they were corrupted. A check that flags 61% of "
    "everything looks like it catches 61% of your planted defects, and has caught nothing. "
    "That one comparison is what turns most of the findings negative, and it is the easiest "
    "thing to leave out of a report.",

    "The check almost everyone writes first -- do two steps overlap? -- has the highest "
    "recall in the sweep and carries no information at all. Sliding every timestamp by the "
    "same amount cannot create an overlap, so its recall of 0.60 to 0.74 matches its own "
    "baseline to three decimals at every rate. On annotator drift it scores below that "
    "baseline: worse than not looking. A second check separates one error label almost "
    "perfectly -- it fires on 97.1% of the episodes tagged Missing Step and on 2.0% of the "
    "rest -- by reading the answer key out of its own input: the value it keys on is how "
    "the dataset records a step the participant skipped. Left unscreened, a benchmark ranks "
    "that circular check first and the working one last.",

    "Two more results about how these checks get validated. A corpus-wide quality score of "
    "61% hides a per-recipe range of 15% to 100% -- two recipes flagged in full, another at "
    "3 of 20 -- so a number that passes on average can fail completely for one subgroup. "
    "And \u201cdoes my check also catch the real errors in this dataset?\u201d is not a valid test "
    "unless the real errors are the same kind as the planted ones. Here they were not: "
    "planted errors are wrong timestamps, real ones are a person doing the wrong thing. "
    "32 statistical tests, 0 significant, against about 1.6 expected by chance alone.",

    "A language model given the same information as the cheap checks, for $2.63, beats them "
    "on one defect out of four and scores below baseline on another. Its best-looking score "
    "came from a side channel rather than from detecting the defect it was credited with.",

    "The question underneath all of this is what a defect costs a model trained on it, and "
    "that needs a clean baseline with room to fall. My first attempt had none, so I moved "
    "to PushT, a public corpus anyone can download, and a graded endpoint -- how much of "
    "the target area the robot covers, rather than pass or fail. Eight ACT policies, 20,000 "
    "steps and 500 evaluation episodes each, 19 hours on one Mac at no cost. Shifting the "
    "action track half a second against its observations costs 0.136 of task coverage per "
    "unit of defect rate, 95% CI [\u22120.233, \u22120.038], p = 0.014, measured across the eight "
    "policies rather than the 4,000 rollouts, because the policy is what was randomised.",

    {"img": "hvdq-dose-response.png",
     "alt": "Mean task coverage against defect rate for eight trained policies. The fitted "
            "line falls 0.136 per unit rate with a 95% confidence band; the two clean arms "
            "sit 0.002 apart, and at a 10% defect rate the two seeds straddle the clean "
            "baseline, one above it and one below."},

    "The two clean arms, trained on identical data with different seeds, land 0.002 apart. "
    "That is the ruler the rest is read against, and it is why two of the eight arms were "
    "spent on a pair that tests nothing. At a 10% defect rate the two seeds straddle that "
    "baseline, one above it and one below: the cost is real and linear, and still smaller "
    "than what a 4,000-episode experiment can resolve. So the defect none of the cheap "
    "checks can see is not harmless "
    "-- it is cheap enough, at realistic rates, to hide inside the measurement.",

    "Two measurement bugs, caught before any number was believed, either of which would have "
    "produced a confident wrong answer. ACT's default re-plan interval executes 100 actions "
    "open-loop per forward pass, which on identical weights was the difference between 0 of "
    "200 and 20 of 200 successes -- the first headroom check failed flat because of it, which "
    "reads exactly like \u201cwrong policy, go rent a GPU\u201d. And the evaluator's subprocess "
    "environment workers crash on this machine; running the environments in the main process "
    "fixed it and ran 23 times faster.",

    "What the earlier, blocked phase can and cannot show. It ran on a private corpus of mine, "
    "so none of its numbers can be audited from outside, and the write-up says so before it "
    "says anything else. What survives is a proxy failure: held-out reach correlation peaked "
    "at 80,000 steps on two machines independently and chose the checkpoint, and that "
    "checkpoint still scored 8 of 450 on rollouts. When the re-plan interval bug turned up, "
    "that 8 of 450 became suspect, so the same checkpoint was re-scored on the same episodes "
    "and seeds at the shorter interval. It returned 2 of 450. The floor was not an artifact "
    "of the setting.",

    "One defect type at one magnitude, on one simulated task, with two training seeds per "
    "cell. The slope is measured, not assumed to generalise. Everything in Phase 8 runs from "
    "the repository against a pinned public snapshot: download, inject, verify, train, "
    "evaluate.",
]


def escaped(text: str) -> str:
    """JSON string body, with "</" hidden from the HTML parser."""
    return json.dumps(text, ensure_ascii=True)[1:-1].replace("</", "<\\u002F")


def render(entry) -> str:
    if isinstance(entry, dict) and "img" in entry:
        return ("{img:" + json.dumps(entry["img"], ensure_ascii=False)
                + ",alt:" + json.dumps(entry["alt"], ensure_ascii=False) + "}")
    if isinstance(entry, dict):
        return "{table:" + json.dumps(entry["table"], ensure_ascii=False) + "}"
    return json.dumps(entry, ensure_ascii=False)


def main() -> None:
    path = ROOT / "index.html"
    lines = path.read_text().split("\n")

    # 1. the page JSON: card stats and the stale details entry
    page_index = next(i for i, line in enumerate(lines)
                      if line.startswith('"<!DOCTYPE html>'))
    page = lines[page_index]
    for what, old, new in (("stats row", OLD_STATS, NEW_STATS),
                           ("negative-finding count", OLD_COUNT, NEW_COUNT),
                           ("details entry", OLD_DETAIL, NEW_DETAIL)):
        enc_old, enc_new = escaped(old), escaped(new)
        assert page.count(enc_old) == 1, f"{what}: expected 1 match, found {page.count(enc_old)}"
        page = page.replace(enc_old, enc_new, 1)
    lines[page_index] = page

    # 2. the module blob: the write-up PORTFOLIO_ORIGINAL never had for this card
    blob_index = next(i for i, line in enumerate(lines)
                      if line.startswith('{"') and '"mime"' in line)
    blob = json.loads(lines[blob_index])
    key = next(k for k, v in blob.items()
               if v.get("compressed") and "PORTFOLIO_ORIGINAL"
               in gzip.decompress(base64.b64decode(v["data"])).decode())
    before = blob[key]["data"]
    source = gzip.decompress(base64.b64decode(before)).decode()
    assert "hvdq: [" not in source, "write-up already present"

    block = "hvdq: [\n" + ",\n".join(render(entry) for entry in PROSE) + "\n],\n"
    source = source.replace("window.PORTFOLIO_ORIGINAL = {\n",
                            "window.PORTFOLIO_ORIGINAL = {\n" + block, 1)
    after = base64.b64encode(gzip.compress(source.encode(), mtime=0)).decode()
    assert before in lines[blob_index]
    lines[blob_index] = lines[blob_index].replace(before, after, 1)

    path.write_text("\n".join(lines))
    print(f"card updated; write-up inserted ({len(PROSE)} blocks)")


if __name__ == "__main__":
    main()
