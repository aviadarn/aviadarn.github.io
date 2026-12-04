"""Add the alloy-rag card, and a RAG tab for it, to the bundled site export.

Same method as add_poke_card.py: index.html is a self-unpacking bundle, and both
data blocks sit inside <script> elements where every "</" is escaped as
"<\\u002F". So this splices in pre-escaped text and leaves the rest of each line
byte for byte as it was. Three edits: a "rag" entry in TOPICS (a new filter tab),
the card in PROJECTS (first after the robotics cards), and the full write-up in
the gzipped PORTFOLIO_ORIGINAL module.

Every number comes from github.com/aviadarn/alloy-rag at 77168af (README.md,
analysis/RESULTS.md, results/).
"""

import base64
import gzip
import json
import pathlib

ROOT = pathlib.Path("/Users/aviad/Documents/aviad-site")

TOPICS_OLD = "const TOPICS = { robots: 'Robotics', data: 'VLM data', perception: 'Perception' };"
TOPICS_NEW = "const TOPICS = { robots: 'Robotics', data: 'VLM data', perception: 'Perception', rag: 'RAG' };"

CARD = """ { id:'alloy', topic:'rag', year:2026, cost:'about $177 API, no GPU', title:'What actually helps a RAG system read science papers?',
   short:"A question-answering system over 169 materials-science papers, scored against values that experts pulled from the papers by hand, not against LLM-written answers. I chose every setting on 6 dev papers, wrote the test analysis down in advance, then ran 13 held-out papers once. The hard part is finding the right passage, not reading it.",
   num:'74 \\u2192 91%', numLabel:'test accuracy before and after one LLM-written context sentence per chunk',
   caught:'Four findings from the 6 dev papers did not hold on the 13 test papers. Fixed-size chunks cost 21 points on dev and made no clear difference on test, which is why the test analysis was written down first.',
   img:A+'alloy-rag-test.png', repo:'https://github.com/aviadarn/alloy-rag',
   stats:[{v:'91.4%',l:'test accuracy, hybrid search + chunk contexts'},{v:'13 of 15',l:'remaining failures where the right passage was never found'},{v:'93.8\\u2013100%',l:'accuracy when the right passage is given'},{v:'0 of 4',l:'pre-registered comparisons that were clear wins'}],
   details:["The questions come from LitXBench\\u2019s expert annotations of 19 alloy papers, hidden among 150 open-access distractor papers. Every accuracy has a 95% interval over papers.","One short sentence per chunk, written once by Claude Haiku for $1.96, fixed 25 questions that hybrid search missed. The gain stays positive whichever test paper is left out.","A free retrieval-only sweep of six ideas on dev, then one pre-registered test run of the winners: +1.7 points, no clear difference, as I predicted in writing.","I tried to grow the test set with LLM-written labels. The labeller matched 69% of the expert rows against an 80% bar set in advance, so I stopped. An independent human dataset matches 70% of the same rows."],
   limits:'13 test papers give wide intervals, and growing the test set failed, so even the 17-point context gain is not clear. One answer model (Claude Opus 5.5) and one field of science.' },
"""

PROSE = [
    "Labs that run AI over science papers need to know two things: does the system find the right number, and is an improvement real or just noise? I built a question-answering system over high-entropy-alloy papers and, mainly, the evaluation around it.",
    "The questions come from LitXBench (Chong & Colindres 2026), where experts recorded 403 measured values from 19 alloy papers, for example the yield strength of one alloy after one heat treatment. I turned them into 321 questions and hid the 19 papers among 150 open-access distractor papers, so the system must find the right paper before it can answer. The split is by paper: 6 dev papers for every design choice, and 13 test papers used only at the end.",
    "On dev I compared BM25, dense search, hybrid search, an LLM-written context sentence on every chunk, fixed-size chunks, a tuned fusion weight, and an agent that searches up to five times. Three reference rows frame them: no search at all, the right passage given, and the whole right paper given. Before the first test run I wrote down the main metric, the comparisons, and the rule for calling a difference clear: its 95% interval over papers must exclude 0, and it must be larger than the gap between two identical runs (0.6 points).",
    "Test results, 190 questions from 13 held-out papers (answer model: Claude Opus 5.5):",
    {"table": [["system", "test accuracy", "95% interval"],
               ["closed book (no search)", "9.7%", "0.0–21.3"],
               ["dense search", "61.1%", "41.4–79.7"],
               ["hybrid (BM25 + dense)", "74.3%", "49.7–94.0"],
               ["BM25", "76.6%", "56.3–92.8"],
               ["hybrid, fixed-size chunks", "79.4%", "61.5–90.5"],
               ["hybrid + chunk contexts", "91.4%", "76.8–97.4"],
               ["agent, up to 5 searches", "93.1%", "83.3–98.1"],
               ["v2 retrieval", "93.1%", "80.0–98.5"],
               ["whole right paper given (ceiling)", "96.6%", "85.4–100.0"]]},
    "Search is the bottleneck. Given the right passage, the model answers 93.8–100% of questions correctly. In the contexts row, 13 of the 15 failures are the model answering “not found” because the passage was never retrieved. It never made up a value.",
    "The biggest gain was cheap: one sentence per chunk saying what the chunk is about, written once by Claude Haiku for $1.96. Test accuracy went from 74.3% to 91.4%, and the right chunk reached the top 10 for 17 points more questions. By my own rule the accuracy gain is still not clear, because its interval touches 0; the retrieval gain is clear. I report it that way instead of changing the rule after seeing the result.",
    "Four dev findings did not hold on test. Fixed-size chunks cost 21 points on dev and made no clear difference on test. A dense-search weight that looked fine on dev was clearly worse on test (−5.7 points). With only 6 dev papers, one paper can move a result, which is why the test analysis was fixed in advance.",
    "Then retrieval v2: six ideas from recent RAG practice, each an on/off switch, first measured for free on dev by whether the right chunk was retrieved. A cross-encoder reranker hurt, and 13 of its 14 losses were tables: a model trained on web prose pushes tables down. The three switches that won without a single loss (a bigger embedding model, the neighbouring chunks, and abbreviation expansion) were combined and run once on test: +1.7 points, no clear difference, which is what I had predicted in writing.",
    "Thirteen test papers give wide intervals, so I tried to grow the test set. Before labelling any new paper, an LLM labelled the 19 gold papers as a gate, with a bar of 80% agreement set in advance. It reached 69%, so I stopped. To see how strict that bar was, I compared an independent, hand-curated dataset (MPEA) on the same papers: it matches 70% of the expert rows, mostly because the two teams record different values. Where both record the same alloy and property, they agree on 108 of 114 values.",
    "A second gate checked each answer instead of the labelling style, with GPT reading the whole paper for every question. On the dev papers it kept 54 of 131 questions, and 37 of the 41 that could be compared agreed with the experts (0.90). But the checks cost about $10 per paper, so I stopped before the test papers. Afterwards I scored each check as a confidence signal. The judge’s flag for “another value in the paper could be taken for the answer” separated right from wrong answers well (AUC 0.87); the blind re-answer check was a coin flip (0.51). That analysis came after the stop, so it decides nothing until a pre-registered run tests it.",
    "Next I would grow the test set with answers checked against the paper, through an API that caches the paper so the checks cost a fraction of what they did, and with a judge taught the experts’ conventions (for example, that 23 °C means room temperature).",
]


def escaped(text: str) -> str:
    """JSON string body, with "</" hidden from the HTML parser."""
    return json.dumps(text, ensure_ascii=True)[1:-1].replace("</", "<\\u002F")


def render(entry) -> str:
    if isinstance(entry, dict):
        return "{table:" + json.dumps(entry["table"], ensure_ascii=False) + "}"
    return json.dumps(entry, ensure_ascii=False)


def main() -> None:
    path = ROOT / "index.html"
    lines = path.read_text().split("\n")

    page_index = next(i for i, line in enumerate(lines)
                      if line.startswith('"<!DOCTYPE html>'))
    page = lines[page_index]
    assert "id:'alloy'" not in page, "card already present"
    assert page.count(escaped(TOPICS_OLD)) == 1, "TOPICS line not found"
    page = page.replace(escaped(TOPICS_OLD), escaped(TOPICS_NEW), 1)
    anchor = escaped(" { id:'vlm',")
    assert page.count(anchor) == 1, "anchor card not found"
    page = page.replace(anchor, escaped(CARD) + anchor, 1)
    lines[page_index] = page

    blob_index = next(i for i, line in enumerate(lines)
                      if line.startswith('{"') and '"mime"' in line)
    blob = json.loads(lines[blob_index])
    key = next(k for k, v in blob.items()
               if v.get("compressed") and "PORTFOLIO_ORIGINAL"
               in gzip.decompress(base64.b64decode(v["data"])).decode())
    before = blob[key]["data"]
    source = gzip.decompress(base64.b64decode(before)).decode()
    assert "alloy: [" not in source, "prose already present"

    block = "alloy: [\n" + ",\n".join(render(entry) for entry in PROSE) + "\n],\n"
    source = source.replace("window.PORTFOLIO_ORIGINAL = {\n",
                            "window.PORTFOLIO_ORIGINAL = {\n" + block, 1)
    after = base64.b64encode(gzip.compress(source.encode(), mtime=0)).decode()
    assert before in lines[blob_index]
    lines[blob_index] = lines[blob_index].replace(before, after, 1)

    path.write_text("\n".join(lines))
    print("RAG tab, card and prose inserted")


if __name__ == "__main__":
    main()
