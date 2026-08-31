# Spot-check workflow for synthetic tasks

1. Generate tasks: `python scripts/generate_data.py`
2. Review `human_verified=true` tasks (variant=1 per capability×difficulty):
   - `HF-E01`, `HF-M01`, `HF-H01`
   - `EM-E01`, `EM-M01`, `EM-H01`
   - `CF-E01`, `CF-M01`, `CF-H01`
3. For each task verify:
   - abstracts are self-consistent except planted contradictions (ContradictionFind)
   - oracle `evidence_ids` exist in input abstracts
   - required fields are sufficient for rule grader
4. Record issues in GitHub Issues; regenerate with updated templates if needed.

Target: >=10% human_verified coverage in v0.1 (9/36 tasks flagged, variant=1).
