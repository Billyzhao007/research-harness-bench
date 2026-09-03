#!/usr/bin/env python3
"""Offline arXiv abstract curation for RHB gold set (no paratera / LLM API).

Fetches public arXiv Atom API over HTTP and maps abstracts into EM/CF-style tasks.
Falls back to template expansion when network is unavailable.
"""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from rhb.synth.generate import generate_tasks, split_tasks
from rhb.tasks.loader import save_tasks
from rhb.tasks.schema import (
    CapabilityTag,
    Difficulty,
    ResearchTask,
    RubricWeights,
    TaskInput,
    TaskOracle,
)

ATOM_NS = {"a": "http://www.w3.org/2005/Atom"}

DEFAULT_QUERIES = [
    'cat:cs.LG AND ti:"federated learning"',
    'cat:cs.LG AND ti:"graph neural"',
    'cat:cs.AI AND ti:"retrieval augmented"',
    'cat:cs.CV AND ti:"diffusion"',
    'cat:cs.CL AND ti:"large language"',
    'cat:cs.LG AND ti:"reinforcement learning"',
    'cat:q-bio.BM AND ti:"protein"',
    'cat:stat.ML AND ti:"causal"',
]


def fetch_arxiv(query: str, *, max_results: int = 8) -> list[dict]:
    base = "http://export.arxiv.org/api/query"
    params = urllib.parse.urlencode(
        {
            "search_query": query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "relevance",
            "sortOrder": "descending",
        }
    )
    url = f"{base}?{params}"
    req = urllib.request.Request(
        url, headers={"User-Agent": "ResearchHarness-Bench/0.1 (curation)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    root = ET.fromstring(raw)
    papers: list[dict] = []
    for entry in root.findall("a:entry", ATOM_NS):
        eid = (entry.findtext("a:id", default="", namespaces=ATOM_NS) or "").strip()
        title = re.sub(
            r"\s+", " ", (entry.findtext("a:title", default="", namespaces=ATOM_NS) or "").strip()
        )
        summary = re.sub(
            r"\s+", " ", (entry.findtext("a:summary", default="", namespaces=ATOM_NS) or "").strip()
        )
        arxiv_id = eid.rsplit("/abs/", 1)[-1] if "/abs/" in eid else eid
        if title and summary:
            papers.append({"arxiv_id": arxiv_id, "title": title, "abstract": summary})
    return papers


def _make_em_from_papers(papers: list[dict], idx: int, difficulty: Difficulty) -> ResearchTask:
    n = {"easy": 2, "medium": 3, "hard": 4}[difficulty.value]
    selected = papers[:n]
    while len(selected) < n and papers:
        selected.append(papers[len(selected) % len(papers)])
    task_id = f"EM-ARX-{difficulty.value[:1].upper()}{idx:02d}"
    abstracts = []
    evidence_ids = []
    for i, p in enumerate(selected, start=1):
        aid = f"{task_id}-A{i}"
        evidence_ids.append(aid)
        abstracts.append(f"[{aid}] (arXiv:{p['arxiv_id']}) {p['title']}. {p['abstract'][:900]}")
    return ResearchTask(
        task_id=task_id,
        capability_tag=CapabilityTag.EVIDENCE_MERGE,
        difficulty=difficulty,
        variant=1,
        human_verified=False,
        input=TaskInput(
            background="Curated multi-paper literature synthesis from arXiv abstracts.",
            abstracts=abstracts,
            question=(
                "Synthesize a research conclusion. Cite evidence ids. "
                "Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions."
            ),
        ),
        oracle=TaskOracle(
            required_fields=[
                "conclusion",
                "supporting_evidence",
                "opposing_evidence",
                "open_questions",
            ],
            evidence_ids=evidence_ids,
            expected_conclusion="Evidence is mixed; claims require careful protocol alignment.",
        ),
        rubric_weights=RubricWeights(evidence_grounding=0.35, task_success=0.25),
        metadata={"source": "arxiv", "arxiv_ids": [p["arxiv_id"] for p in selected]},
    )


def _make_cf_from_papers(papers: list[dict], idx: int, difficulty: Difficulty) -> ResearchTask:
    n = {"easy": 2, "medium": 3, "hard": 4}[difficulty.value]
    selected = papers[:n]
    while len(selected) < n and papers:
        selected.append(papers[len(selected) % len(papers)])
    task_id = f"CF-ARX-{difficulty.value[:1].upper()}{idx:02d}"
    abstracts = []
    evidence_ids = []
    for i, p in enumerate(selected, start=1):
        aid = f"{task_id}-A{i}"
        evidence_ids.append(aid)
        # lightly emphasize potential conflict phrasing for first two
        prefix = "Main claim conflicts with peer studies. " if i <= 2 else ""
        abstracts.append(
            f"[{aid}] (arXiv:{p['arxiv_id']}) {prefix}{p['title']}. {p['abstract'][:900]}"
        )
    return ResearchTask(
        task_id=task_id,
        capability_tag=CapabilityTag.CONTRADICTION_FIND,
        difficulty=difficulty,
        variant=1,
        human_verified=False,
        input=TaskInput(
            background="Conflicting reports across related arXiv abstracts.",
            abstracts=abstracts,
            question=(
                "Identify contradictions, causes, and reconciliation experiments. "
                "Return JSON: contradictions, causes, reconciliation_experiments."
            ),
        ),
        oracle=TaskOracle(
            required_fields=["contradictions", "causes", "reconciliation_experiments"],
            contradiction_points=["protocol", "dataset", "metric", "claim"],
            evidence_ids=evidence_ids[:2],
            validation_steps=[
                "re-run with unified preprocessing",
                "check whether evaluation protocol differs",
            ],
        ),
        rubric_weights=RubricWeights(task_success=0.30, evidence_grounding=0.30),
        metadata={"source": "arxiv", "arxiv_ids": [p["arxiv_id"] for p in selected]},
    )


def build_gold_50(*, use_arxiv: bool = True, sleep_s: float = 3.0) -> list[ResearchTask]:
    """36 template + up to 14 arXiv-curated (or template extras) → 50."""
    base = generate_tasks()  # 36
    extras: list[ResearchTask] = []
    papers_pool: list[dict] = []

    if use_arxiv:
        for q in DEFAULT_QUERIES:
            try:
                batch = fetch_arxiv(q, max_results=6)
                papers_pool.extend(batch)
                time.sleep(sleep_s)
            except Exception as exc:  # noqa: BLE001
                print(f"WARN arXiv fetch failed for {q!r}: {exc}")

    # dedupe by arxiv_id
    seen: set[str] = set()
    unique: list[dict] = []
    for p in papers_pool:
        if p["arxiv_id"] not in seen:
            seen.add(p["arxiv_id"])
            unique.append(p)

    diffs = [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD, Difficulty.MEDIUM]
    need = 14
    if len(unique) >= 4:
        for i in range(need):
            chunk = unique[i * 2 : i * 2 + 4] or unique[:4]
            diff = diffs[i % len(diffs)]
            if i % 2 == 0:
                extras.append(_make_em_from_papers(chunk, i + 1, diff))
            else:
                extras.append(_make_cf_from_papers(chunk, i + 1, diff))
    else:
        # Offline fallback: extra template variants with shifted ids
        print("INFO: insufficient arXiv papers; expanding templates for gold_50")
        more = generate_tasks(variants=2)
        for i, t in enumerate(more[:need]):
            t = t.model_copy(
                update={
                    "task_id": f"{t.task_id}-X{i + 1}",
                    "metadata": {**t.metadata, "source": "template_expand"},
                }
            )
            extras.append(t)

    gold = list(base) + extras[:need]
    # ensure exactly 50
    while len(gold) < 50:
        t = generate_tasks(variants=1)[len(gold) % 9]
        gold.append(
            t.model_copy(
                update={
                    "task_id": f"{t.task_id}-PAD{len(gold)}",
                    "metadata": {**t.metadata, "source": "template_pad"},
                }
            )
        )
    return gold[:50]


def main() -> None:
    parser = argparse.ArgumentParser(description="Curate gold_50 offline (arXiv HTTP, no LLM)")
    parser.add_argument("--output", default="data/v2/gold_50.jsonl")
    parser.add_argument("--no-arxiv", action="store_true", help="Skip network; template-only")
    parser.add_argument("--sleep", type=float, default=3.0, help="Delay between arXiv queries")
    parser.add_argument("--also-split", action="store_true", help="Also write data/v2/dev|test")
    args = parser.parse_args()

    gold = build_gold_50(use_arxiv=not args.no_arxiv, sleep_s=args.sleep)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    save_tasks(gold, out)
    print(f"Wrote {len(gold)} tasks → {out}")

    if args.also_split:
        # For gold set: keep template split semantics on base 36; arxiv extras → dev
        base = [t for t in gold if not str(t.task_id).startswith(("EM-ARX", "CF-ARX"))]
        arx = [t for t in gold if str(t.task_id).startswith(("EM-ARX", "CF-ARX"))]
        if len(base) >= 36:
            dev, test = split_tasks(base[:36])
            dev = list(dev) + arx + base[36:]
        else:
            dev, test = split_tasks(gold)
        save_tasks(dev, Path("data/v2/dev/tasks.jsonl"))
        save_tasks(test, Path("data/v2/test/tasks.jsonl"))
        print(f"Also wrote data/v2/dev ({len(dev)}) and data/v2/test ({len(test)})")

    # provenance sidecar
    meta = {
        "n": len(gold),
        "sources": {},
    }
    for t in gold:
        src = t.metadata.get("source", "template")
        meta["sources"][src] = meta["sources"].get(src, 0) + 1
    Path(out.parent / "gold_50_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
