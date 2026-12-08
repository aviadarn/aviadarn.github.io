"""alloy-rag card: add the third try to grow the test set (MPEA's human labels, stopped at $0).

index.html is a self-unpacking bundle. The card list lives in a JSON string inside a <script> block
and the prose in a gzip+base64 module inside another, so every "</" in either is escaped as
"<\\u002F". This swaps one card sentence and inserts one write-up paragraph, each checked to
match exactly once, and leaves everything around them byte for byte.

Every number comes from github.com/aviadarn/alloy-rag at 0e91fab
(results/mpea-test-split-funnel.md, README.md).
"""

import base64
import gzip
import json
import pathlib

ROOT = pathlib.Path("/Users/aviad/Documents/aviad-site")

DETAIL_OLD = ("I tried to grow the test set with LLM-written labels. The labeller matched 69% of the expert rows "
              "against an 80% bar set in advance, so I stopped. An independent human dataset matches 70% of the "
              "same rows.")
DETAIL_NEW = ("Every try to grow the test set stopped at a bar set in advance. LLM-written labels matched 69% of the "
              "expert rows (bar 80%), while an independent human dataset matches 70% of the same rows. That "
              "dataset\\u2019s own labels for new papers left 5 usable papers (bar 10): about half its values are "
              "not written in the text, most likely read off figures.")

NEXT_PARAGRAPH = "Next I would grow the test set with answers checked against the paper"
MPEA_PARAGRAPH = (
    "Last, I tried human labels for new papers: the MPEA dataset’s own values for 247 alloy papers outside "
    "LitXBench. Most of those papers are paywalled, and I found free copies of 11. On them, about half of MPEA’s "
    "values are not written anywhere in the text, most likely read off figures, so a system that searches text "
    "cannot answer them. After every free check, 5 papers and 47 questions were left, against a bar of 10 papers "
    "and 100 questions set in advance, so I stopped before spending anything."
)


def escaped(text: str) -> str:
    """JSON string body, with "</" hidden from the HTML parser."""
    return json.dumps(text, ensure_ascii=True)[1:-1].replace("</", "<\\u002F")


def main() -> None:
    path = ROOT / "index.html"
    lines = path.read_text().split("\n")

    page = next(i for i, line in enumerate(lines) if line.startswith('"<!DOCTYPE html>'))
    before, after = escaped(DETAIL_OLD), escaped(DETAIL_NEW)
    if lines[page].count(before) != 1:
        raise SystemExit("alloy card detail not found exactly once")
    lines[page] = lines[page].replace(before, after, 1)

    blob_index = next(i for i, line in enumerate(lines) if line.startswith('{"') and '"mime"' in line)
    blob = json.loads(lines[blob_index])
    key = next(k for k, v in blob.items()
               if v.get("compressed") and "PORTFOLIO_ORIGINAL"
               in gzip.decompress(base64.b64decode(v["data"])).decode())
    data = blob[key]["data"]
    source = gzip.decompress(base64.b64decode(data)).decode()
    if "the MPEA dataset’s own values" in source:
        raise SystemExit("MPEA paragraph already present")
    anchor = ',\n"' + NEXT_PARAGRAPH
    if source.count(anchor) != 1:
        raise SystemExit("alloy 'Next I would' paragraph not found exactly once")
    source = source.replace(anchor, ",\n" + json.dumps(MPEA_PARAGRAPH, ensure_ascii=False) + anchor, 1)
    new_data = base64.b64encode(gzip.compress(source.encode(), mtime=0)).decode()
    assert data in lines[blob_index]
    lines[blob_index] = lines[blob_index].replace(data, new_data, 1)

    path.write_text("\n".join(lines))
    print("alloy card and write-up updated with the MPEA try")


if __name__ == "__main__":
    main()
