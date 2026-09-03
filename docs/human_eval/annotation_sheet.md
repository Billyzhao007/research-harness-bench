# RHB 人类标注工作表

> 盲评：勿查看 oracle 或 rule grader 分数。
> 评分尺度：`0.0, 0.25, 0.5, 0.75, 1.0`（离散）。

## HE-001 — HF-E01 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in protein structure prediction explores retrieval-augmented fine-tuning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_retrieval_mechanism",
      "statement": "Retrieval-augmented fine-tuning improves protein structure prediction because retrieved homologous or structurally similar examples provide task-relevant mechanistic signal beyond what the baseline model already encodes.",
      "status": "Uncited hypothesis: no abstracts with evidence IDs were provided, so this claim is not grounded in a supplied [ID].",
      "falsifiable_prediction": "Real, target-relevant retrievals outperform no-retrieval and matched retrieval-control conditions when architecture, optimizer, compute, training schedule, and splits are held fixed."
    },
    {
      "id": "H2_optimization_regularization",
      "statement": "Observed gains from retrieval-augmented fine-tuning are primarily caused by optimization, regularization, input-length, or compute effects introduced by the fine-tuning setup rather than by the semantic content of retrieved proteins.",
      "status": "Uncited hypothesis: no abstracts with evidence IDs were provided, so this claim is not grounded in a supplied [ID].",
      "falsifiable_prediction": "Random, corrupted, shuffled, or content-free retrieval inputs perform statistically similarly to real retrievals when parameter count, token budget, batch composition, gradient steps, and memory footprint are matched."
    },
    {
      "id": "H3_dataset_protocol_interaction",
      "statement": "Retrieval benefits depend on dataset composition and evaluation protocol, with larger apparent gains when test proteins have close neighbors in the retrieval database or when permissive splits allow high similarity between train, retrieval, and test examples.",
      "status": "Uncited hypothesis: no abstracts with evidence IDs were provided, so this claim is not grounded in a supplied [ID].",
      "falsifiable_prediction": "Retrieval gains shrink or disappear under strict temporal, family-level, or low-sequence-identity splits, but remain larger under permissive or similarity-rich evaluation settings."
    }
  ],
  "validation_steps": [
    {
      "step": "Define controlled baselines",
      "details": "Use the same pretrained structure model, architecture, optimizer, learning-rate schedule, number of gradient updates, batch size, random seeds, and evaluation metrics across all conditions. Include at minimum: no fine-tuning, standard non-retrieval fine-tuning, retrieval-augmented fine-tuning with real retrievals, and retrieval-augmented fine-tuning with matched controls.",
      "tests_hypotheses": [
        "H1_retrieval_mechanism",
        "H2_optimization_regularization"
      ]
    },
    {
      "step": "Create retrieval-control conditions",
      "details": "Compare real retrievals against random retrievals, shuffled retrieval-target pairings, corrupted retrieval features, retrievals with masked sequence or structure fields, and sequence-similarity-matched but structurally uninformative retrievals if such controls can be constructed without leakage.",
      "tests_hypotheses": [
        "H1_retrieval_mechanism",
        "H2_optimization_regularization"
      ]
    },
    {
      "step": "Stratify by retrieval relevance",
      "details": "Before evaluation, partition targets by maximum retrieval similarity, structural similarity where available, protein family, novelty, length, and disorder or multimer status if relevant to the task. Estimate effects within each stratum rather than reporting only aggregate means.",
      "tests_hypotheses": [
        "H1_retrieval_mechanism",
        "H3_dataset_protocol_interaction"
      ]
    },
    {
      "step": "Run strict split comparisons",
      "details": "Evaluate the same trained conditions under multiple split protocols: random split, temporal split, family-level holdout, and low-identity holdout. Ensure retrieval databases are frozen according to the intended evaluation date or split rule.",
      "tests_hypotheses": [
        "H3_dataset_protocol_interacti

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-002 — EM-E01 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on multimodal large language models.

### Abstracts

- [EM-E01-A1] We investigate multimodal large language models with contrastive pretraining. Experiments on ImageNet-1k report top-1 accuracy of 73%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-E01-A2] We investigate multimodal large language models with contrastive pretraining. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, contrastive pretraining appears to be a promising approach for multimodal large language models because it is associated with both reasonable ImageNet-1k accuracy and improved computational efficiency. The evidence supports a likely accuracy-efficiency trade-off: one study reports 73% top-1 accuracy and improved robustness, while the other reports a 35% FLOPs reduction and reduced compute cost. However, the conclusion should remain cautious because both abstracts note limited ablations and possible distribution shift beyond ImageNet-1k [EM-E01-A1] [EM-E01-A2].",
  "supporting_evidence": [
    {
      "id": "EM-E01-A1",
      "evidence": "Contrastive pretraining achieved 73% top-1 accuracy on ImageNet-1k and improved robustness, supporting its effectiveness for multimodal large language models [EM-E01-A1]."
    },
    {
      "id": "EM-E01-A2",
      "evidence": "Contrastive pretraining reduced FLOPs by 35% in ImageNet-1k experiments and reduced compute cost, supporting its efficiency benefits [EM-E01-A2]."
    },
    {
      "id": "EM-E01-A1; EM-E01-A2",
      "evidence": "Both abstracts describe an accuracy-efficiency trade-off, suggesting that the method's main research value may lie in balancing performance, robustness, and compute cost rather than maximizing only one metric [EM-E01-A1] [EM-E01-A2]."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-E01-A1",
      "evidence": "The accuracy result is limited to ImageNet-1k, and the abstract flags limited ablations plus potential distribution shift beyond ImageNet-1k, weakening generalization claims [EM-E01-A1]."
    },
    {
      "id": "EM-E01-A2",
      "evidence": "The efficiency result is also tied to ImageNet-1k experiments, with limited ablations and possible distribution shift beyond ImageNet-1k, so broader compute-performance conclusions remain uncertain [EM-E01-A2]."
    }
  ],
  "open_questions": [
    "Does the 35% FLOPs reduction preserve the reported 73% top-1 accuracy, or do these results come from different configurations? The abstracts do not specify [EM-E01-A1] [EM-E01-A2].",
    "How does contrastive pretraining perform on datasets beyond ImageNet-1k, especially under distribution shift? Both abstracts flag this as a limitation [EM-E01-A1] [EM-E01-A2].",
    "Which ablation factors explain the observed robustness, accuracy, and efficiency effects? Both abstracts state that ablations are limited [EM-E01-A1] [EM-E01-A2]."
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-003 — CF-E01 (ContradictionFind, easy)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in protein structure prediction.

### Abstracts

- [CF-E01-A1] This paper studies protein structure prediction using curriculum learning. Main claim: X causes Y. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-E01-A2] This paper studies protein structure prediction using curriculum learning. Main claim: Y causes X. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "The two abstracts make opposite causal claims in the same broad setting of protein structure prediction using curriculum learning: one claims X causes Y, while the other claims Y causes X.",
      "evidence": [
        {
          "id": "CF-E01-A1",
          "claim": "This paper studies protein structure prediction using curriculum learning and makes the main claim that X causes Y."
        },
        {
          "id": "CF-E01-A2",
          "claim": "This paper studies protein structure prediction using curriculum learning and makes the main claim that Y causes X."
        }
      ],
      "uncertainty": "The abstracts do not define X or Y, so the precise nature of the causal reversal cannot be determined from the provided text."
    },
    {
      "description": "The studies appear non-identical in evaluation setup because one uses protocol P1 and the other uses protocol P2, which could make the causal claims difficult to compare directly.",
      "evidence": [
        {
          "id": "CF-E01-A1",
          "claim": "Evaluation follows protocol P1 with matched preprocessing where noted."
        },
        {
          "id": "CF-E01-A2",
          "claim": "Evaluation follows protocol P2 with matched preprocessing where noted."
        }
      ],
      "uncertainty": "The abstracts do not describe P1 or P2, so this is a comparability contradiction rather than proof that the protocols caused the opposite causal conclusions."
    }
  ],
  "causes": [
    {
      "hypothesis": "Evaluation protocol differences may explain the contradiction.",
      "rationale": "The abstracts report opposite causal claims while using different evaluation protocols: P1 in CF-E01-A1 and P2 in CF-E01-A2. Protocol-specific choices could affect whether X appears to cause Y or Y appears to cause X.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "This is plausible but not proven, because the abstracts do not specify how P1 and P2 differ."
    },
    {
      "hypothesis": "Preprocessing differences may explain the contradiction.",
      "rationale": "Both abstracts say preprocessing is matched only 'where noted,' leaving open the possibility that some preprocessing steps differ between studies. Such differences could affect the observed relationship between X and Y.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "The abstracts do not identify which preprocessing steps were matched or unmatched, so this remains speculative."
    },
    {
      "hypothesis": "The causal relationship may be context-dependent or bidirectional.",
      "rationale": "CF-E01-A1 reports X causes Y, whereas CF-E01-A2 reports Y causes X. If both studies are valid under their own conditions, the relationship might depend on protocol, preprocessing, curriculum stage, model behavior, or other unstated experimental conditions.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "The abstracts do not provide temporal, mechanistic, or intervention details needed to confirm bidirectional or context-dependent causality."
    },
    {
      "hypothesis": "Cross-study reproducibility limitations may contribute to the disagreement.",
      "rationale": "Both abstracts discuss implications for reproducibility and cross-study comparison, while also differing in causal claim and evaluation protocol.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "The abstracts do not state whether reproducibility issues were observed directly or merely discussed as implications."
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Run both analyses under shared evaluation protocols.",
      "design": "Use a crossed design that applies both causal analyses under both P1 and P2: A1-style analysis with P1, A1-style analysis with P2, A2-style analysis with P1, and A

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-004 — HF-E02 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in protein structure prediction explores sparse mixture-of-experts, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_specialization",
      "statement": "Sparse mixture-of-experts improves protein structure prediction because learned routing assigns inputs to experts that specialize in structurally or biologically meaningful regimes, such as MSA depth, sequence length, fold novelty, contact density, or template availability.",
      "falsifiable_prediction": "MoE gains should concentrate in specific strata, routing should be stable across seeds, and routing decisions should have measurable association with structural or data-regime features. Randomizing, freezing, or permuting routing at inference should reduce performance if specialization is causal.",
      "evidence_status": "Uncertain: no abstracts were provided, so this hypothesis is not grounded in cited prior evidence."
    },
    {
      "id": "H2_optimization_regularization",
      "statement": "Sparse mixture-of-experts improves performance mainly through optimization, regularization, or parameter-capacity effects rather than meaningful expert specialization.",
      "falsifiable_prediction": "MoE gains should persist even when expert assignment is random, fixed, hash-based, or weakly interpretable, provided active compute, total parameters, optimizer, data, and training budget are matched.",
      "evidence_status": "Uncertain: no abstracts were provided, so this hypothesis is not grounded in cited prior evidence."
    },
    {
      "id": "H3_evaluation_protocol_artifact",
      "statement": "Reported sparse-MoE gains are primarily artifacts of dataset composition, baseline mismatch, compute mismatch, hyperparameter tuning, or evaluation protocol rather than a robust modeling advantage.",
      "falsifiable_prediction": "Apparent gains should shrink or disappear under matched baselines, identical training data, equalized active FLOPs and wall-clock budget, blind test splits, seed sweeps, and standardized metrics across in-distribution and out-of-distribution targets.",
      "evidence_status": "Uncertain: no abstracts were provided, so this hypothesis is not grounded in cited prior evidence."
    }
  ],
  "validation_steps": [
    {
      "step": "Establish matched baselines",
      "details": "Train a dense baseline, sparse-MoE model, dense widened model, and fixed-routing or random-routing expert model using the same data, optimizer family, number of updates, batch size policy, active FLOPs, wall-clock budget, and hyperparameter search budget."
    },
    {
      "step": "Separate active compute from total capacity",
      "details": "Run two matching regimes: one matched on active parameters and FLOPs, and one matched on total parameters. This distinguishes sparse conditional computation from simple parameter-count effects."
    },
    {
      "step": "Use stratified evaluation",
      "details": "Report aggregate metrics and slice-level metrics across MSA depth, sequence length, fold novelty, template availability, contact density, and target difficulty. Include in-distribution validation, temporally split test sets, and structurally novel targets."
    },
    {
      "step": "Measure expert specialization",
      "details": "Compute routing entropy, expert load balance, seed-to-seed routing stability, mutual information between expert assignment and structural/data strata, per-expert performance, and representation clustering. Compare learned routing against random, fixed, and hash routing."
    },
    {
      "step": "Run routing interventions",
      "details": "At inference, freeze routing, randomize routing, permute expert identities, force top-k alternatives, and disable high-use experts. H1 is supported only if performance depends on learned routing in ways aligned with interpretable strata."
    },
    {
      "step": "Probe optimization effects",
      "details": "Track training loss, validation loss, gradient variance, calibration, convergence speed, expert collapse, load-balancing loss, and sensitivity to learning

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-005 — EM-E02 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on causal inference in healthcare.

### Abstracts

- [EM-E02-A1] We investigate causal inference in healthcare with curriculum learning. Experiments on ImageNet-1k report top-1 accuracy of 74%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-E02-A2] We investigate causal inference in healthcare with curriculum learning. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "The abstracts suggest that curriculum learning may be a promising approach for causal inference in healthcare, but the evidence is preliminary and indicates a trade-off between performance and efficiency rather than a clear across-the-board gain. One abstract reports improved robustness with 74% top-1 accuracy on ImageNet-1k, while the other reports a 35% FLOPs reduction, so the method may help either accuracy-related robustness or compute efficiency depending on the objective [EM-E02-A1] [EM-E02-A2].",
  "supporting_evidence": [
    {
      "id": "EM-E02-A1",
      "claim": "Curriculum learning improved robustness, with reported top-1 accuracy of 74% on ImageNet-1k, while the abstract explicitly frames this as part of a trade-off between accuracy and efficiency."
    },
    {
      "id": "EM-E02-A2",
      "claim": "Curriculum learning reduced compute cost, with a reported 35% FLOPs reduction on ImageNet-1k, while the abstract explicitly frames this as part of a trade-off between accuracy and efficiency."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-E02-A1",
      "claim": "The abstract notes limited ablations and possible distribution shift beyond ImageNet-1k, which weakens confidence that the observed robustness generalizes to healthcare settings."
    },
    {
      "id": "EM-E02-A2",
      "claim": "The abstract notes limited ablations and possible distribution shift beyond ImageNet-1k, which weakens confidence that the compute savings generalize to healthcare settings without loss in other metrics."
    }
  ],
  "open_questions": [
    "Do the reported accuracy and FLOPs results hold on actual healthcare datasets rather than ImageNet-1k [EM-E02-A1] [EM-E02-A2]?",
    "What is the magnitude of the trade-off between accuracy and efficiency under different curriculum settings [EM-E02-A1] [EM-E02-A2]?",
    "Would additional ablations show whether the gains are robust or sensitive to distribution shift [EM-E02-A1] [EM-E02-A2]?"
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-006 — CF-E02 (ContradictionFind, easy)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in multimodal large language models.

### Abstracts

- [CF-E02-A1] This paper studies multimodal large language models using retrieval-augmented fine-tuning. Main claim: accuracy improves by 12%. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-E02-A2] This paper studies multimodal large language models using retrieval-augmented fine-tuning. Main claim: accuracy drops by 8%. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "The abstracts report opposite directional effects of retrieval-augmented fine-tuning on multimodal large language model accuracy.",
      "evidence": [
        {
          "id": "CF-E02-A1",
          "claim": "Retrieval-augmented fine-tuning improves accuracy by 12%."
        },
        {
          "id": "CF-E02-A2",
          "claim": "Retrieval-augmented fine-tuning drops accuracy by 8%."
        }
      ],
      "contradiction_type": "directional effect conflict",
      "uncertainty": "The abstracts do not specify datasets, model architectures, retrieval corpus, retrieval quality, fine-tuning settings, metric definitions, or whether the percentages are absolute or relative changes."
    },
    {
      "description": "The reported outcomes may not be directly comparable because the studies use different evaluation protocols while making conflicting accuracy claims about the same high-level method.",
      "evidence": [
        {
          "id": "CF-E02-A1",
          "claim": "Evaluation follows protocol P1."
        },
        {
          "id": "CF-E02-A2",
          "claim": "Evaluation follows protocol P2."
        }
      ],
      "contradiction_type": "comparability conflict",
      "uncertainty": "The abstracts identify P1 and P2 but do not define how the protocols differ, so it is uncertain whether the protocols alone explain the opposing results."
    }
  ],
  "causes": [
    {
      "hypothesis": "Evaluation protocol difference",
      "explanation": "A likely cause is that CF-E02-A1 evaluates under protocol P1, while CF-E02-A2 evaluates under protocol P2. The sign reversal could arise if P1 and P2 differ in task mix, scoring rules, test distribution, robustness criteria, or handling of retrieved context.",
      "evidence": ["CF-E02-A1", "CF-E02-A2"],
      "uncertainty": "The abstracts name the protocols but do not describe them, so the specific mechanism is unknown."
    },
    {
      "hypothesis": "Incomplete preprocessing alignment",
      "explanation": "Both abstracts state that evaluation uses matched preprocessing 'where noted.' This wording leaves open the possibility that some preprocessing choices differed. In multimodal models, differences in image preprocessing, text formatting, retrieval input formatting, or modality alignment could plausibly affect whether retrieval-augmented fine-tuning helps or hurts.",
      "evidence": ["CF-E02-A1", "CF-E02-A2"],
      "uncertainty": "The abstracts do not specify which preprocessing steps were matched or which were not."
    },
    {
      "hypothesis": "Context-dependent retrieval effect",
      "explanation": "Both abstracts study retrieval-augmented fine-tuning, but the abstracts do not specify retrieval corpus quality, retrieval relevance, train-test overlap, or noise in retrieved content. The method could improve accuracy when retrieval supplies useful evidence and reduce accuracy when retrieval injects misleading or irrelevant information.",
      "evidence": ["CF-E02-A1", "CF-E02-A2"],
      "uncertainty": "This is a plausible branch rather than a directly demonstrated cause, because neither abstract describes retrieval quality or retrieved-content behavior."
    },
    {
      "hypothesis": "Metric or reporting mismatch",
      "explanation": "CF-E02-A1 reports a 12% accuracy improvement, while CF-E02-A2 reports an 8% accuracy drop. If one study reports absolute percentage-point change and the other reports relative percentage change, or if the underlying accuracy metrics differ across P1 and P2, the results may be less directly contradictory than they appear.",
      "evidence": ["CF-E02-A1", "CF-E02-A2"],
      "uncertainty": "The abstracts do not define the accuracy metric or clarify absolute versus relative percentage change."
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Cross-protocol replication",
      "design": "Run the CF-E02-A1 setup under both P1 and P2, and run th

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-007 — HF-E03 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in reinforcement learning for robotics explores sparse mixture-of-experts, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanistic_specialization",
      "claim": "Sparse mixture-of-experts improves robotic RL because experts specialize by state, skill, task, or contact regime, yielding better policy structure than a dense model under matched compute.",
      "citation_status": "Uncited hypothesis: no abstracts or [ID] tags were provided, so this cannot be grounded in supplied literature."
    },
    {
      "id": "H2_optimization_capacity",
      "claim": "Sparse mixture-of-experts improves robotic RL mainly through optimization or effective capacity effects, not through meaningful expert specialization.",
      "citation_status": "Uncited hypothesis: no abstracts or [ID] tags were provided, so this cannot be grounded in supplied literature."
    },
    {
      "id": "H3_protocol_artifact",
      "claim": "Reported sparse mixture-of-experts gains are contingent on dataset choice, baseline strength, seed selection, or evaluation protocol rather than reflecting a robust algorithmic advantage.",
      "citation_status": "Uncited hypothesis: no abstracts or [ID] tags were provided, so this cannot be grounded in supplied literature."
    }
  ],
  "validation_steps": [
    {
      "tests": [
        "Train sparse MoE policies and dense baselines with matched active FLOPs, optimizer, replay or demonstration data, environment steps, wall-clock budget, and evaluation cadence.",
        "Measure routing entropy, expert-task mutual information, expert-state clustering, cross-task expert reuse, and contact-regime routing patterns.",
        "Run interventions: freeze the router, shuffle router assignments, ablate individual experts, force uniform routing, and transfer experts across related tasks.",
        "Support H1 if performance gains correlate with stable, interpretable expert specialization and collapse under routing disruption while matched dense baselines do not recover the gap."
      ],
      "hypothesis_ids": [
        "H1_mechanistic_specialization"
      ]
    },
    {
      "tests": [
        "Compare sparse MoE against dense widened policies, dense parameter-matched policies, active-compute-matched policies, and randomly routed MoE controls.",
        "Hold constant gradient updates, batch size, optimizer, learning-rate schedule, replay ratio, total environment interaction, and normalization strategy.",
        "Track learning curves, final return, sample efficiency, gradient norms, activation sparsity, router load balance, seed variance, and memory bandwidth or wall-clock costs.",
        "Support H2 if MoE gains disappear under carefully matched dense capacity or optimization budgets, or if gains persist with random or non-semantic routing."
      ],
      "hypothesis_ids": [
        "H2_optimization_capacity"
      ]
    },
    {
      "tests": [
        "Run one implementation across multiple robotic RL settings: offline imitation-pretrained RL, online sparse-reward manipulation, locomotion, contact-rich dexterity, and multi-task generalization.",
        "Use preregistered train/eval splits, fixed seed sets, identical checkpoint selection rules, equal environment-step budgets, and evaluation on held-out initial states or held-out tasks.",
        "Compare against strong tuned baselines, including dense transformers or MLP policies with the same observation/action interfaces and the same data pipeline.",
        "Report median, interquartile range, bootstrap confidence intervals, failure rates, and per-task rather than only aggregate returns.",
        "Support H3 if MoE improvements concentrate in a narrow benchmark, vanish against stronger baselines, depend on favorable checkpoint selection, or reverse under held-out-task evaluation."
      ],
      "hypothesis_ids": [
        "H3_protocol_artifact"
      ]
    }
  ],
  "rationale": {
    "mechanism_vs_optimization": "H1 and H2 make different predictions under router disruption and dense-capacity matching. H1 predicts specialization-sensitiv

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-008 — EM-E03 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on protein structure prediction.

### Abstracts

- [EM-E03-A1] We investigate protein structure prediction with meta-learning. Experiments on ImageNet-1k report top-1 accuracy of 75%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-E03-A2] We investigate protein structure prediction with meta-learning. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, meta-learning for protein structure prediction appears promising mainly as an efficiency-robustness approach: one study reports robustness improvements with 75% top-1 accuracy on ImageNet-1k [EM-E03-A1], while another reports a 35% FLOPs reduction on ImageNet-1k [EM-E03-A2]. However, the conclusion is provisional because both abstracts frame the findings around an accuracy-efficiency trade-off and share limitations of limited ablations and possible distribution shift beyond ImageNet-1k [EM-E03-A1, EM-E03-A2].",
  "supporting_evidence": [
    {
      "id": "EM-E03-A1",
      "evidence": "Reports 75% top-1 accuracy on ImageNet-1k and observes improved robustness for a meta-learning method applied to protein structure prediction."
    },
    {
      "id": "EM-E03-A2",
      "evidence": "Reports a 35% FLOPs reduction on ImageNet-1k and observes reduced compute cost for a meta-learning method applied to protein structure prediction."
    },
    {
      "id": "EM-E03-A1",
      "evidence": "Identifies an accuracy-efficiency trade-off, suggesting the method's benefits should be evaluated jointly rather than by accuracy alone."
    },
    {
      "id": "EM-E03-A2",
      "evidence": "Also identifies an accuracy-efficiency trade-off, reinforcing that compute savings may come with performance considerations."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-E03-A1",
      "evidence": "The abstract notes limited ablations, which weakens causal confidence in the reported robustness and accuracy findings."
    },
    {
      "id": "EM-E03-A2",
      "evidence": "The abstract notes limited ablations, which weakens confidence that the reported FLOPs reduction generalizes across design choices."
    },
    {
      "id": "EM-E03-A1",
      "evidence": "The abstract flags possible distribution shift beyond ImageNet-1k, limiting certainty about broader applicability."
    },
    {
      "id": "EM-E03-A2",
      "evidence": "The abstract flags possible distribution shift beyond ImageNet-1k, limiting certainty about whether compute reductions hold outside that benchmark."
    }
  ],
  "open_questions": [
    "How well do the reported results transfer from ImageNet-1k to protein-structure-specific benchmarks or real protein structure prediction datasets? This is uncertain because both abstracts report experiments on ImageNet-1k and flag possible distribution shift beyond ImageNet-1k [EM-E03-A1, EM-E03-A2].",
    "What specific ablations would isolate the contribution of meta-learning to robustness, accuracy, and FLOPs reduction? This remains unresolved because both abstracts cite limited ablations [EM-E03-A1, EM-E03-A2].",
    "What is the practical magnitude of the accuracy-efficiency trade-off for protein structure prediction tasks? Both abstracts mention the trade-off, but only one reports accuracy and the other reports FLOPs reduction, so the joint performance profile is uncertain [EM-E03-A1, EM-E03-A2]."
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-009 — CF-E03 (ContradictionFind, easy)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in protein structure prediction.

### Abstracts

- [CF-E03-A1] This paper studies protein structure prediction using contrastive pretraining. Main claim: results hold on in-distribution data. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-E03-A2] This paper studies protein structure prediction using contrastive pretraining. Main claim: fails on out-of-distribution data. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "The abstracts appear to conflict on the effectiveness of contrastive pretraining for protein structure prediction: one reports that results hold, while the other reports failure.",
      "evidence": [
        {
          "id": "CF-E03-A1",
          "claim": "Contrastive pretraining results hold on in-distribution data, evaluated under protocol P1 with matched preprocessing where noted."
        },
        {
          "id": "CF-E03-A2",
          "claim": "Contrastive pretraining fails on out-of-distribution data, evaluated under protocol P2 with matched preprocessing where noted."
        }
      ],
      "assessment": "This is an apparent contradiction, not a confirmed direct contradiction, because the abstracts differ in both data regime and evaluation protocol: in-distribution/P1 in [CF-E03-A1] versus out-of-distribution/P2 in [CF-E03-A2]."
    }
  ],
  "causes": [
    {
      "hypothesis": "Distribution shift",
      "explanation": "A likely reconciliation is that contrastive pretraining performs adequately on in-distribution protein structure prediction cases but does not generalize to out-of-distribution cases.",
      "evidence": [
        "[CF-E03-A1] states that results hold on in-distribution data.",
        "[CF-E03-A2] states that the method fails on out-of-distribution data."
      ],
      "uncertainty": "The abstracts do not describe the source, magnitude, or biological nature of the distribution shift, so the mechanism of failure cannot be determined from the provided evidence."
    },
    {
      "hypothesis": "Evaluation protocol differences",
      "explanation": "The differing conclusions may be partly caused by evaluation protocol differences, since [CF-E03-A1] uses P1 while [CF-E03-A2] uses P2.",
      "evidence": [
        "[CF-E03-A1] reports evaluation under protocol P1.",
        "[CF-E03-A2] reports evaluation under protocol P2."
      ],
      "uncertainty": "The abstracts do not define P1 or P2, so it is unclear whether the protocols differ in metrics, splits, preprocessing requirements, thresholds, baselines, or statistical testing."
    },
    {
      "hypothesis": "Incomplete preprocessing alignment",
      "explanation": "Both abstracts say preprocessing was matched 'where noted,' which leaves open the possibility that some preprocessing choices differed and affected cross-study comparability.",
      "evidence": [
        "[CF-E03-A1] says evaluation follows protocol P1 with matched preprocessing where noted.",
        "[CF-E03-A2] says evaluation follows protocol P2 with matched preprocessing where noted.",
        "[CF-E03-A1] and [CF-E03-A2] both discuss reproducibility and cross-study comparison."
      ],
      "uncertainty": "The abstracts do not specify which preprocessing steps were matched, which were unmatched, or whether preprocessing differences were material."
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Cross-protocol re-evaluation",
      "design": "Evaluate the in-distribution setting from [CF-E03-A1] under P2 and the out-of-distribution setting from [CF-E03-A2] under P1, while holding model, training data, and preprocessing constant where possible.",
      "purpose": "Separate the effect of evaluation protocol from the effect of data distribution.",
      "supported_by": [
        "[CF-E03-A1] evaluates in-distribution data under P1.",
        "[CF-E03-A2] evaluates out-of-distribution data under P2."
      ],
      "uncertainty": "The feasibility depends on details of P1 and P2 that are not included in the abstracts."
    },
    {
      "experiment": "Unified distribution benchmark",
      "design": "Run the same contrastive-pretrained protein structure prediction model on both in-distribution and out-of-distribution splits using one shared evaluation protocol and one fully specified preprocessing pipeline.",
      "purpose": "Test whether the positive result in [CF-E03-A1] and the negative result

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-010 — HF-E04 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in federated learning explores retrieval-augmented fine-tuning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{"hypotheses": ["H1: retrieval-augmented fine-tuning improves primary metric in federated learning", "H2: gains are due to optimization rather than architecture", "H3: effect disappears under distribution shift"], "validation_steps": ["controlled ablation on core module", "matched baseline under same data split", "statistical significance check on primary metric"], "rationale": "Each hypothesis isolates a distinct mechanism and can be falsified.", "branches": [{"id": "b1", "content": "architecture-centric explanation"}, {"id": "b2", "content": "data-centric explanation"}]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-011 — EM-E04 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on protein structure prediction.

### Abstracts

- [EM-E04-A1] We investigate protein structure prediction with self-supervised objectives. Experiments on ImageNet-1k report top-1 accuracy of 76%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-E04-A2] We investigate protein structure prediction with self-supervised objectives. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{"conclusion": "self-supervised objectives shows mixed but promising evidence in protein structure prediction.", "supporting_evidence": ["EM-E04-A1"], "opposing_evidence": ["EM-E04-A2"], "open_questions": ["Need unified evaluation protocol", "Require larger sample"]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-012 — CF-E04 (ContradictionFind, easy)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in time-series forecasting.

### Abstracts

- [CF-E04-A1] This paper studies time-series forecasting using self-supervised objectives. Main claim: gains come from better representation. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-E04-A2] This paper studies time-series forecasting using self-supervised objectives. Main claim: gains come from data augmentation only. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{"contradictions": ["mechanism claim: 'gains come from better representation' vs 'gains come from data augmentation only'", "mechanism claim"], "causes": ["Different evaluation protocols", "Distinct dataset splits"], "reconciliation_experiments": ["re-run both studies with unified preprocessing", "check whether evaluation protocol differs"]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-013 — HF-M01 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in causal inference in healthcare explores curriculum learning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_overlap_support",
      "claim": "Curriculum learning improves causal effect estimation through a causal-data mechanism: training first on patients with stronger covariate overlap or less extreme propensities helps the model learn less biased representations before introducing harder low-overlap cases. This is a proposed hypothesis from the prompt context; no abstracts were provided, so no empirical claim can be grounded with [ID] tags.",
      "distinguishing_prediction": "Benefits should be largest in high-confounding or low-overlap regimes, should improve representation balance and subgroup effect estimates, and should depend on the curriculum being ordered by overlap-related difficulty."
    },
    {
      "id": "H2_optimization_stability",
      "claim": "Curriculum learning improves results mainly through optimization effects rather than causal structure: easier early examples reduce gradient variance, instability, or poor early minima. This is a proposed hypothesis from the prompt context; no abstracts were provided, so no empirical claim can be grounded with [ID] tags.",
      "distinguishing_prediction": "Curriculum gains should be reproducible by non-causal optimization controls such as warm starts, learning-rate schedules, gradient clipping, easier loss schedules, or balanced mini-batch construction, even when curriculum ordering is not based on causal overlap."
    },
    {
      "id": "H3_evaluation_protocol_artifact",
      "claim": "Reported gains are not a stable property of curriculum learning but arise from evaluation protocol choices such as dataset splits, weak baselines, unequal hyperparameter budgets, early stopping, or compute mismatch. This is a proposed hypothesis from the prompt context; no abstracts were provided, so no empirical claim can be grounded with [ID] tags.",
      "distinguishing_prediction": "The apparent advantage should shrink or disappear under repeated splits, matched compute, equal tuning budgets, stronger baselines, and preregistered metrics."
    }
  ],
  "validation_steps": [
    {
      "step": "Build controlled curriculum variants",
      "details": "Compare overlap-based curricula, outcome-loss-based curricula, random ordering, reversed ordering, and anti-curricula. Keep architecture, total updates, batch size, early stopping policy, and hyperparameter search budget fixed."
    },
    {
      "step": "Create mechanism-sensitive regimes",
      "details": "Run experiments on datasets or simulations with controlled confounding strength, treatment imbalance, overlap violation, outcome noise, and treatment-effect heterogeneity. H1 is supported only if overlap-based curricula help specifically when overlap and confounding make causal estimation difficult."
    },
    {
      "step": "Instrument optimization dynamics",
      "details": "Track gradient variance, gradient norm spikes, loss curvature proxies, convergence speed, validation loss, and stability across seeds. H2 is supported if these traces explain the gains and optimization-matched baselines recover similar performance."
    },
    {
      "step": "Measure causal-specific outcomes",
      "details": "Evaluate PEHE where ground truth is available, ATE error, policy value, treatment-effect calibration, representation balance, propensity calibration, and subgroup errors across overlap strata. H1 requires improvements on causal metrics beyond ordinary predictive loss."
    },
    {
      "step": "Use strict protocol controls",
      "details": "Repeat across many seeds and splits; use identical compute budgets; tune baselines and curricula with the same search space; report confidence intervals; avoid selecting checkpoints by test-set causal metrics. H3 is supported if gains vanish under these controls."
    },
    {
      "step": "Run ablations that separate ordering from weighting",
      "details": "Compare curriculum ordering against equivalent static sample weighting and

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-014 — EM-M01 (EvidenceMerge, medium)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on reinforcement learning for robotics.

### Abstracts

- [EM-M01-A1] We investigate reinforcement learning for robotics with meta-learning. Experiments on ImageNet-1k report top-1 accuracy of 73%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M01-A2] We investigate reinforcement learning for robotics with meta-learning. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M01-A3] We investigate reinforcement learning for robotics with meta-learning. Experiments on ImageNet-1k report top-1 accuracy of 75%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, meta-learning-based reinforcement learning for robotics appears promising for improving robustness while managing efficiency, but the evidence is indirect for robotics deployment because all reported experiments are on ImageNet-1k rather than robot-specific tasks. The strongest synthesis is that the approach may offer an accuracy-efficiency trade-off: accuracy is reported at 73% and 75% top-1 in two studies, while another reports a 35% FLOPs reduction, with all three abstracts noting limited ablations and possible distribution shift beyond ImageNet-1k [EM-M01-A1, EM-M01-A2, EM-M01-A3].",
  "supporting_evidence": [
    {
      "id": "EM-M01-A1",
      "evidence": "Reports 73% top-1 accuracy on ImageNet-1k and observes improved robustness for meta-learning-based reinforcement learning for robotics, while noting an accuracy-efficiency trade-off [EM-M01-A1]."
    },
    {
      "id": "EM-M01-A2",
      "evidence": "Reports a 35% FLOPs reduction on ImageNet-1k and observes reduced compute cost, supporting the efficiency side of the proposed trade-off [EM-M01-A2]."
    },
    {
      "id": "EM-M01-A3",
      "evidence": "Reports 75% top-1 accuracy on ImageNet-1k and observes improved robustness, reinforcing the accuracy and robustness claims from a similar setting [EM-M01-A3]."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-M01-A1",
      "evidence": "The abstract identifies limited ablations and potential distribution shift beyond ImageNet-1k, weakening confidence that the robustness finding generalizes to robotics settings [EM-M01-A1]."
    },
    {
      "id": "EM-M01-A2",
      "evidence": "The compute-cost result is reported on ImageNet-1k and carries the same limitations of limited ablations and possible distribution shift, so it does not directly establish efficiency gains in embodied robotic tasks [EM-M01-A2]."
    },
    {
      "id": "EM-M01-A3",
      "evidence": "Despite higher reported top-1 accuracy, the abstract also notes limited ablations and potential distribution shift beyond ImageNet-1k, leaving generalization uncertain [EM-M01-A3]."
    }
  ],
  "open_questions": [
    "Do the reported robustness improvements on ImageNet-1k transfer to actual robotic control, manipulation, navigation, or sim-to-real settings [EM-M01-A1, EM-M01-A3]?",
    "What is the precise relationship between the reported 73-75% top-1 accuracy and the 35% FLOPs reduction; are these achieved by the same model configuration or different trade-off points [EM-M01-A1, EM-M01-A2, EM-M01-A3]?",
    "Would broader ablations confirm that meta-learning itself drives the observed robustness and compute improvements [EM-M01-A1, EM-M01-A2, EM-M01-A3]?",
    "How severe is distribution shift beyond ImageNet-1k for robotics-relevant visual and sensory inputs [EM-M01-A1, EM-M01-A2, EM-M01-A3]?"
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-015 — CF-M01 (ContradictionFind, medium)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in neurosymbolic reasoning.

### Abstracts

- [CF-M01-A1] This paper studies neurosymbolic reasoning using retrieval-augmented fine-tuning. Main claim: X causes Y. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M01-A2] This paper studies neurosymbolic reasoning using retrieval-augmented fine-tuning. Main claim: Y causes X. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M01-A3] This paper studies neurosymbolic reasoning using retrieval-augmented fine-tuning. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "Direct causal-direction contradiction: CF-M01-A1 reports the main claim 'X causes Y,' while CF-M01-A2 reports the main claim 'Y causes X' in the same broad research setting of neurosymbolic reasoning using retrieval-augmented fine-tuning.",
      "abstracts": ["CF-M01-A1", "CF-M01-A2"],
      "evidence": {
        "CF-M01-A1": "States: 'Main claim: X causes Y' and uses evaluation protocol P1 with matched preprocessing where noted.",
        "CF-M01-A2": "States: 'Main claim: Y causes X' and uses evaluation protocol P2 with matched preprocessing where noted."
      },
      "uncertainty": "The abstracts do not define X, Y, P1, or P2, so the contradiction is verified only at the stated causal-direction level."
    },
    {
      "description": "Possible consistency tension: CF-M01-A3 says its results are consistent with prior work, but the provided abstract set includes mutually opposed causal claims from CF-M01-A1 and CF-M01-A2.",
      "abstracts": ["CF-M01-A3", "CF-M01-A1", "CF-M01-A2"],
      "evidence": {
        "CF-M01-A3": "States: 'Main claim: results are consistent with prior work' and uses evaluation protocol P3 with matched preprocessing where noted.",
        "CF-M01-A1": "States: 'Main claim: X causes Y.'",
        "CF-M01-A2": "States: 'Main claim: Y causes X.'"
      },
      "uncertainty": "This is not a confirmed contradiction because CF-M01-A3 does not identify which prior work it aligns with. It may align with CF-M01-A1, CF-M01-A2, or work outside the provided abstracts."
    }
  ],
  "causes": [
    {
      "hypothesis": "Protocol-dependent causal estimates",
      "explanation": "A likely cause is that the studies use different evaluation protocols: P1 in CF-M01-A1, P2 in CF-M01-A2, and P3 in CF-M01-A3. These protocol differences could produce different causal conclusions.",
      "supported_by": ["CF-M01-A1", "CF-M01-A2", "CF-M01-A3"],
      "uncertainty": "The abstracts do not describe P1, P2, or P3, so this remains a hypothesis rather than a demonstrated cause."
    },
    {
      "hypothesis": "Only partially matched preprocessing",
      "explanation": "All three abstracts say preprocessing is matched 'where noted,' which implies that matching may be conditional or incomplete. Unmatched preprocessing choices could contribute to different results across CF-M01-A1, CF-M01-A2, and CF-M01-A3.",
      "supported_by": ["CF-M01-A1", "CF-M01-A2", "CF-M01-A3"],
      "uncertainty": "The abstracts do not specify which preprocessing steps were matched or left unmatched."
    },
    {
      "hypothesis": "Different operationalizations of X and Y",
      "explanation": "CF-M01-A1 and CF-M01-A2 make opposite causal claims about X and Y. One possible explanation is that X and Y were defined, measured, or scored differently under P1 and P2.",
      "supported_by": ["CF-M01-A1", "CF-M01-A2"],
      "uncertainty": "The abstracts do not define X or Y, so this is plausible but not directly evidenced."
    },
    {
      "hypothesis": "Different reference sets for prior work",
      "explanation": "CF-M01-A3 claims consistency with prior work, but it does not name that prior work. It could be referring to evidence compatible with CF-M01-A1, evidence compatible with CF-M01-A2, or another line of work not represented in the provided abstracts.",
      "supported_by": ["CF-M01-A3", "CF-M01-A1", "CF-M01-A2"],
      "uncertainty": "The prior work referenced by CF-M01-A3 is unspecified."
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Cross-protocol replication matrix",
      "design": "Run the same retrieval-augmented fine-tuning setup under P1, P2, and P3 while holding dataset, model initialization, retrieval corpus, and preprocessing fixed.",
      "goal": "Test whether the causal-direction difference between CF-M01-A1 and CF-M01-A2 is caused by evaluation protocol differences, and determine where CF-M01-A3's P3 result falls.",
      "linked_abstracts

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-016 — HF-M02 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in causal inference in healthcare explores Bayesian optimization, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_effect",
      "statement": "Bayesian optimization improves causal inference performance because it selects configurations that better support causal mechanisms, such as improved balance, overlap, effective sample size, calibration of treatment effects, or robustness to confounding. Uncertainty: no abstracts or citation IDs were provided, so this is an uncited, falsifiable hypothesis rather than a claim grounded in evidence."
    },
    {
      "id": "H2_optimization_effect",
      "statement": "Bayesian optimization improves reported performance mainly through more efficient hyperparameter search and compute allocation, independent of causal mechanism-specific improvements. Uncertainty: no abstracts or citation IDs were provided, so this is an uncited, falsifiable hypothesis rather than a claim grounded in evidence."
    },
    {
      "id": "H3_protocol_artifact",
      "statement": "Reported gains are driven by evaluation protocol choices, dataset properties, or weak baselines rather than a stable advantage of Bayesian optimization. Uncertainty: no abstracts or citation IDs were provided, so this is an uncited, falsifiable hypothesis rather than a claim grounded in evidence."
    }
  ],
  "validation_steps": [
    {
      "hypothesis_id": "H1_mechanism_effect",
      "steps": [
        "Run Bayesian optimization, random search, grid search, and expert defaults under matched trial counts, wall-clock limits, seeds, and search spaces.",
        "Measure causal diagnostics alongside final performance: standardized mean differences, propensity overlap, effective sample size, treatment-effect calibration, subgroup error, and sensitivity to unobserved confounding.",
        "Test mediation: estimate whether improvements in balance or overlap explain improvements in treatment-effect error.",
        "Falsification criterion: reject H1 if Bayesian optimization improves final outcome metrics without improving mechanism-facing diagnostics, or if diagnostic improvements do not predict treatment-effect performance."
      ]
    },
    {
      "hypothesis_id": "H2_optimization_effect",
      "steps": [
        "Compare Bayesian optimization with random search, Hyperband or ASHA, grid search, and expert defaults using identical model classes, preprocessing, validation objectives, search spaces, and compute budgets.",
        "Plot best-so-far validation and test curves against number of trials, GPU hours, and wall-clock time.",
        "Repeat with search spaces narrowed around expert defaults and widened to include low-quality regions.",
        "Falsification criterion: reject H2 if Bayesian optimization remains superior after matching compute, trial count, early stopping rules, and search-space design while also showing causal-diagnostic improvements that explain the gain."
      ]
    },
    {
      "hypothesis_id": "H3_protocol_artifact",
      "steps": [
        "Pre-register a factorial benchmark varying dataset, treatment prevalence, confounding strength, outcome noise, sample size, split strategy, baseline strength, and target metric.",
        "Include synthetic or semi-synthetic datasets where ground-truth treatment effects are known, plus real healthcare datasets where only proxy or policy-relevant metrics are available.",
        "Run all methods with repeated seeds and report confidence intervals, not only best runs.",
        "Perform leave-one-dataset-out and leave-one-protocol-out analyses to test whether gains generalize.",
        "Falsification criterion: reject H3 if Bayesian optimization shows consistent gains across datasets, protocols, and strong baselines, with low sensitivity to split strategy and metric choice."
      ]
    }
  ],
  "rationale": {
    "design_principle": "The hypotheses are mutually testable because H1 predicts improvement through causal diagnostics, H2 predicts improvement through search efficiency without requiring causal-diagnostic changes, 

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-017 — EM-M02 (EvidenceMerge, medium)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on multimodal large language models.

### Abstracts

- [EM-M02-A1] We investigate multimodal large language models with self-supervised objectives. Experiments on ImageNet-1k report top-1 accuracy of 74%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M02-A2] We investigate multimodal large language models with self-supervised objectives. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M02-A3] We investigate multimodal large language models with self-supervised objectives. Experiments on ImageNet-1k report top-1 accuracy of 76%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, self-supervised objectives appear promising for multimodal large language models on ImageNet-1k: they are associated with moderate-to-strong top-1 accuracy of 74% and 76%, improved robustness, and a 35% FLOPs reduction. However, the evidence also consistently suggests an accuracy-efficiency trade-off, and the conclusion should remain cautious because the studies report limited ablations and possible distribution shift beyond ImageNet-1k [EM-M02-A1][EM-M02-A2][EM-M02-A3].",
  "supporting_evidence": [
    {
      "id": "EM-M02-A1",
      "evidence": "Reports 74% top-1 accuracy on ImageNet-1k and observes improved robustness for multimodal large language models using self-supervised objectives [EM-M02-A1]."
    },
    {
      "id": "EM-M02-A3",
      "evidence": "Reports 76% top-1 accuracy on ImageNet-1k and also observes improved robustness under the same broad approach [EM-M02-A3]."
    },
    {
      "id": "EM-M02-A2",
      "evidence": "Reports a 35% FLOPs reduction on ImageNet-1k and observes reduced compute cost, supporting the efficiency benefit of self-supervised objectives [EM-M02-A2]."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-M02-A1",
      "evidence": "The abstract notes a trade-off between accuracy and efficiency, limited ablations, and potential distribution shift beyond ImageNet-1k, which weakens broad generalization claims [EM-M02-A1]."
    },
    {
      "id": "EM-M02-A2",
      "evidence": "Although compute cost is reduced, the abstract frames the result as part of an accuracy-efficiency trade-off and reports limited ablations plus possible distribution shift beyond ImageNet-1k [EM-M02-A2]."
    },
    {
      "id": "EM-M02-A3",
      "evidence": "Despite higher reported accuracy, the abstract repeats concerns about an accuracy-efficiency trade-off, limited ablations, and potential distribution shift beyond ImageNet-1k [EM-M02-A3]."
    }
  ],
  "open_questions": [
    "How stable are the reported accuracy and FLOPs gains across datasets beyond ImageNet-1k, given the stated potential distribution shift [EM-M02-A1][EM-M02-A2][EM-M02-A3]?",
    "Which components of the self-supervised objectives drive robustness, accuracy, and efficiency, given the limitation of limited ablations [EM-M02-A1][EM-M02-A2][EM-M02-A3]?",
    "What is the practical shape of the accuracy-efficiency trade-off: can models preserve the 74-76% top-1 accuracy range while also achieving FLOPs reductions comparable to 35% [EM-M02-A1][EM-M02-A2][EM-M02-A3]?"
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-018 — CF-M02 (ContradictionFind, medium)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in multimodal large language models.

### Abstracts

- [CF-M02-A1] This paper studies multimodal large language models using Bayesian optimization. Main claim: accuracy improves by 12%. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M02-A2] This paper studies multimodal large language models using Bayesian optimization. Main claim: accuracy drops by 8%. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M02-A3] This paper studies multimodal large language models using Bayesian optimization. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "The abstracts report opposite directional accuracy outcomes for multimodal large language models using Bayesian optimization: CF-M02-A1 reports a 12% accuracy improvement, while CF-M02-A2 reports an 8% accuracy drop.",
      "evidence": [
        {
          "id": "CF-M02-A1",
          "claim": "Accuracy improves by 12% under evaluation protocol P1."
        },
        {
          "id": "CF-M02-A2",
          "claim": "Accuracy drops by 8% under evaluation protocol P2."
        }
      ]
    },
    {
      "description": "CF-M02-A3 reports results as consistent with prior work, while CF-M02-A1 and CF-M02-A2 report divergent directional outcomes. This creates a possible contradiction if 'consistent with prior work' implies a single expected direction of effect.",
      "evidence": [
        {
          "id": "CF-M02-A3",
          "claim": "Results are consistent with prior work under evaluation protocol P3."
        },
        {
          "id": "CF-M02-A1",
          "claim": "Accuracy improves by 12% under evaluation protocol P1."
        },
        {
          "id": "CF-M02-A2",
          "claim": "Accuracy drops by 8% under evaluation protocol P2."
        }
      ],
      "uncertainty": "The abstracts do not state what prior work found, so CF-M02-A3 is only a confirmed contradiction if prior work had a specific direction inconsistent with either the improvement in CF-M02-A1 or the drop in CF-M02-A2."
    }
  ],
  "causes": [
    {
      "hypothesis": "Evaluation protocol differences are the most directly supported cause.",
      "rationale": "The positive result is reported with protocol P1, the negative result with protocol P2, and the prior-consistent result with protocol P3.",
      "evidence": [
        "CF-M02-A1",
        "CF-M02-A2",
        "CF-M02-A3"
      ],
      "uncertainty": "The abstracts do not define P1, P2, or P3, so the specific protocol feature responsible cannot be identified from the provided text."
    },
    {
      "hypothesis": "Preprocessing differences may contribute to the conflicting outcomes.",
      "rationale": "Each abstract says evaluation follows its protocol with matched preprocessing 'where noted,' which leaves uncertainty about whether preprocessing was fully matched across P1, P2, and P3.",
      "evidence": [
        "CF-M02-A1",
        "CF-M02-A2",
        "CF-M02-A3"
      ],
      "uncertainty": "The abstracts do not specify which preprocessing steps were matched, which were unmatched, or whether preprocessing differed across the three studies."
    },
    {
      "hypothesis": "The studies may differ in other unstated experimental components, such as benchmark, dataset split, model variant, Bayesian optimization search space, or metric implementation.",
      "rationale": "All three abstracts name the same broad topic and method, but they only disclose different evaluation protocols and do not confirm that all other experimental components are identical.",
      "evidence": [
        "CF-M02-A1",
        "CF-M02-A2",
        "CF-M02-A3"
      ],
      "uncertainty": "This is a plausible explanation for cross-study disagreement, but these components are not directly described in the abstracts."
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Run the same multimodal large language model, dataset, Bayesian optimization setup, preprocessing pipeline, and metric implementation under protocols P1, P2, and P3.",
      "purpose": "Isolate whether the evaluation protocol alone can reproduce the 12% improvement, 8% drop, and prior-consistent result.",
      "linked_evidence": [
        "CF-M02-A1",
        "CF-M02-A2",
        "CF-M02-A3"
      ]
    },
    {
      "experiment": "Run a protocol-by-preprocessing factorial study crossing P1, P2, and P3 with fully matched preprocessing and each study's original preprocessing.",
      "purpose": "Test whether preprocessing differences, alone or interacting with pro

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-019 — HF-M03 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in reinforcement learning for robotics explores Bayesian optimization, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1",
      "statement": "The improvement is mainly an optimizer effect: Bayesian optimization will beat matched-budget baselines when the model, reward, and task family are held fixed.",
      "distinctive_prediction": "The advantage persists broadly across tasks after matching environment interactions, wall-clock time, and tuning budget."
    },
    {
      "id": "H2",
      "statement": "The improvement is mechanism-specific: Bayesian optimization helps mainly on expensive, noisy, or highly nonconvex robotics objectives and not on easier tasks.",
      "distinctive_prediction": "The advantage appears selectively in harder task strata and shrinks or vanishes in easier strata."
    },
    {
      "id": "H3",
      "statement": "The apparent gain is mostly an evaluation artifact from dataset choice, baseline tuning, or protocol differences rather than a true algorithmic advantage.",
      "distinctive_prediction": "The advantage weakens substantially or disappears under a unified protocol with identical seeds, compute, tuning budget, stopping rule, and data splits."
    }
  ],
  "validation_steps": [
    "Lock a single benchmark suite and evaluation protocol before any tuning.",
    "Run Bayesian optimization, random search, evolutionary search, and the paper baseline under identical environment-interaction, wall-clock, and hyperparameter-search budgets.",
    "Use at least 10 seeds per task and report paired task-level comparisons.",
    "Stratify tasks by noise, horizon, and reward smoothness to test whether any benefit concentrates in harder strata.",
    "Repeat the full comparison under a second benchmark or split to check protocol robustness.",
    "Run ablations that separate acquisition strategy, surrogate model, and tuning budget from the rest of the pipeline."
  ],
  "rationale": "These three hypotheses are mutually testable because they make different predictions about where the effect should survive controls. H1 predicts a broad matched-budget win, H2 predicts a selective win only in difficult landscapes, and H3 predicts collapse under stricter protocol control. The validation plan isolates mechanism from optimization and from evaluation artifacts. Uncertainty remains because no source abstracts were provided in the prompt, so this is a falsifiable research design rather than a claim about existing evidence."
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-020 — EM-M03 (EvidenceMerge, medium)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on multimodal large language models.

### Abstracts

- [EM-M03-A1] We investigate multimodal large language models with sparse mixture-of-experts. Experiments on ImageNet-1k report top-1 accuracy of 75%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M03-A2] We investigate multimodal large language models with sparse mixture-of-experts. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M03-A3] We investigate multimodal large language models with sparse mixture-of-experts. Experiments on ImageNet-1k report top-1 accuracy of 77%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, sparse mixture-of-experts multimodal large language models appear to offer a promising accuracy-efficiency trade-off on ImageNet-1k: they report competitive top-1 accuracy of 75% and 77%, improved robustness, and a 35% FLOPs reduction that lowers compute cost [EM-M03-A1, EM-M03-A2, EM-M03-A3]. However, the conclusion should be treated as provisional because all abstracts note limited ablations and possible distribution shift beyond ImageNet-1k [EM-M03-A1, EM-M03-A2, EM-M03-A3].",
  "supporting_evidence": [
    {
      "id": "EM-M03-A1",
      "evidence": "Reports 75% top-1 accuracy on ImageNet-1k and observes improved robustness, while framing the method as involving an accuracy-efficiency trade-off."
    },
    {
      "id": "EM-M03-A2",
      "evidence": "Reports a 35% FLOPs reduction on ImageNet-1k and observes reduced compute cost, supporting the efficiency side of the trade-off."
    },
    {
      "id": "EM-M03-A3",
      "evidence": "Reports 77% top-1 accuracy on ImageNet-1k and observes improved robustness, reinforcing the accuracy and robustness findings."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-M03-A1",
      "evidence": "No direct opposing result is reported, but the abstract notes limited ablations and potential distribution shift beyond ImageNet-1k."
    },
    {
      "id": "EM-M03-A2",
      "evidence": "No direct opposing result is reported, but the abstract notes limited ablations and potential distribution shift beyond ImageNet-1k."
    },
    {
      "id": "EM-M03-A3",
      "evidence": "No direct opposing result is reported, but the abstract notes limited ablations and potential distribution shift beyond ImageNet-1k."
    }
  ],
  "open_questions": [
    "How much of the reported accuracy, robustness, and FLOPs improvements is attributable specifically to sparse mixture-of-experts design choices, given the limited ablations noted in all abstracts [EM-M03-A1, EM-M03-A2, EM-M03-A3]?",
    "Do the ImageNet-1k findings generalize to other datasets, modalities, and deployment settings, given the stated risk of distribution shift beyond ImageNet-1k [EM-M03-A1, EM-M03-A2, EM-M03-A3]?",
    "What is the precise trade-off curve between accuracy, robustness, and compute cost, since the abstracts report separate accuracy and FLOPs outcomes but do not provide a unified comparison across all metrics [EM-M03-A1, EM-M03-A2, EM-M03-A3]?"
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-021 — CF-M03 (ContradictionFind, medium)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in multimodal large language models.

### Abstracts

- [CF-M03-A1] This paper studies multimodal large language models using curriculum learning. Main claim: results hold on in-distribution data. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M03-A2] This paper studies multimodal large language models using curriculum learning. Main claim: fails on out-of-distribution data. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M03-A3] This paper studies multimodal large language models using curriculum learning. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "The abstracts report divergent outcomes for curriculum learning in multimodal large language models: CF-M03-A1 says results hold on in-distribution data, while CF-M03-A2 says the method fails on out-of-distribution data.",
      "evidence": ["CF-M03-A1", "CF-M03-A2"],
      "interpretation": "This is an apparent or conditional contradiction rather than a strict logical contradiction, because the claims are made under different data regimes: in-distribution in CF-M03-A1 and out-of-distribution in CF-M03-A2."
    },
    {
      "description": "CF-M03-A3 says results are consistent with prior work, while CF-M03-A2 reports failure on out-of-distribution data for the same broad topic, curriculum learning in multimodal large language models.",
      "evidence": ["CF-M03-A2", "CF-M03-A3"],
      "interpretation": "This is only a possible contradiction. It would be a direct conflict if the prior work referenced by CF-M03-A3 claimed robustness or success on out-of-distribution data. The abstracts do not specify what prior work found, so the contradiction is uncertain."
    },
    {
      "description": "The abstracts make cross-study claims about the same method family while using different evaluation protocols: P1 in CF-M03-A1, P2 in CF-M03-A2, and P3 in CF-M03-A3.",
      "evidence": ["CF-M03-A1", "CF-M03-A2", "CF-M03-A3"],
      "interpretation": "This is an evaluation-level inconsistency rather than a direct result contradiction. Different protocols could make results appear conflicting even if the underlying model behavior is compatible across studies."
    }
  ],
  "causes": [
    {
      "cause": "Distribution shift",
      "explanation": "The most directly supported cause is that curriculum learning may hold on in-distribution data but fail under out-of-distribution evaluation.",
      "evidence": ["CF-M03-A1", "CF-M03-A2"]
    },
    {
      "cause": "Evaluation protocol differences",
      "explanation": "The studies use different protocols: P1, P2, and P3. Protocol differences could affect measured outcomes and cross-study comparability.",
      "evidence": ["CF-M03-A1", "CF-M03-A2", "CF-M03-A3"],
      "uncertainty": "The abstracts name the protocols but do not describe how P1, P2, and P3 differ."
    },
    {
      "cause": "Preprocessing may not be fully matched",
      "explanation": "All three abstracts state that evaluation follows a protocol with matched preprocessing 'where noted,' which leaves uncertainty about whether preprocessing was identical across studies.",
      "evidence": ["CF-M03-A1", "CF-M03-A2", "CF-M03-A3"],
      "uncertainty": "The abstracts do not specify which preprocessing steps were matched, unmatched, or merely noted."
    },
    {
      "cause": "Different scope of claims",
      "explanation": "CF-M03-A1 makes an in-distribution claim, CF-M03-A2 makes an out-of-distribution claim, and CF-M03-A3 makes a prior-work consistency claim. These claim scopes are not identical.",
      "evidence": ["CF-M03-A1", "CF-M03-A2", "CF-M03-A3"]
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Cross protocol and data distribution in a single controlled evaluation.",
      "design": "Evaluate the same curriculum-learning multimodal large language model setup on both in-distribution and out-of-distribution data under P1, P2, and P3.",
      "tests": [
        "Whether the CF-M03-A1 in-distribution result holds across P1, P2, and P3.",
        "Whether the CF-M03-A2 out-of-distribution failure holds across P1, P2, and P3.",
        "Whether CF-M03-A3's consistency-with-prior-work result is specific to P3 or generalizes to P1 and P2."
      ],
      "evidence_basis": ["CF-M03-A1", "CF-M03-A2", "CF-M03-A3"]
    },
    {
      "experiment": "Standardize preprocessing across all evaluations.",
      "design": "Repeat P1, P2, and P3 using a fully documented shared preprocessing pipeline, then compare results with the original matched-preprocessi

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-022 — HF-M04 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in reinforcement learning for robotics explores self-supervised objectives, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{"hypotheses": ["H1: self-supervised objectives improves primary metric in reinforcement learning for robotics", "H2: gains are due to optimization rather than architecture", "H3: effect disappears under distribution shift"], "validation_steps": ["controlled ablation on core module", "matched baseline under same data split", "statistical significance check on primary metric"], "rationale": "Each hypothesis isolates a distinct mechanism and can be falsified.", "branches": [{"id": "b1", "content": "architecture-centric explanation"}, {"id": "b2", "content": "data-centric explanation"}]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-023 — EM-M04 (EvidenceMerge, medium)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on multimodal large language models.

### Abstracts

- [EM-M04-A1] We investigate multimodal large language models with attention-based aggregation. Experiments on ImageNet-1k report top-1 accuracy of 76%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M04-A2] We investigate multimodal large language models with attention-based aggregation. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-M04-A3] We investigate multimodal large language models with attention-based aggregation. Experiments on ImageNet-1k report top-1 accuracy of 78%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{"conclusion": "attention-based aggregation shows mixed but promising evidence in multimodal large language models.", "supporting_evidence": ["EM-M04-A1"], "opposing_evidence": ["EM-M04-A2", "EM-M04-A3"], "open_questions": ["Need unified evaluation protocol", "Require larger sample"]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-024 — CF-M04 (ContradictionFind, medium)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in graph neural networks.

### Abstracts

- [CF-M04-A1] This paper studies graph neural networks using contrastive pretraining. Main claim: gains come from better representation. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M04-A2] This paper studies graph neural networks using contrastive pretraining. Main claim: gains come from data augmentation only. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-M04-A3] This paper studies graph neural networks using contrastive pretraining. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{"contradictions": ["mechanism claim: 'gains come from better representation' vs 'gains come from data augmentation only'", "mechanism claim"], "causes": ["Different evaluation protocols", "Distinct dataset splits"], "reconciliation_experiments": ["re-run both studies with unified preprocessing", "check whether evaluation protocol differs"]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-025 — HF-H01 (HypothesisFork, hard)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in graph neural networks explores attention-based aggregation, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_attention_selectivity",
      "hypothesis": "Attention-based aggregation improves performance because learned neighbor weights selectively emphasize task-relevant neighbors. Uncertainty: no abstracts or [ID] tags were provided, so this is a falsifiable research hypothesis rather than a grounded literature claim.",
      "distinguishing_prediction": "After controlling optimization and model capacity, attention models should still outperform matched non-attention aggregators, and performance should drop when learned attention weights are randomized, permuted, or replaced with uniform weights after training."
    },
    {
      "id": "H2_optimization_capacity_regularization",
      "hypothesis": "Observed gains are mainly caused by optimization, parameter count, architecture details, or implicit regularization rather than attention selectivity itself. Uncertainty: no abstracts or [ID] tags were provided, so this is a falsifiable research hypothesis rather than a grounded literature claim.",
      "distinguishing_prediction": "Attention models should outperform weak baselines but lose their advantage against controls matched for parameters, depth, normalization, dropout, residual connections, training budget, and hyperparameter search."
    },
    {
      "id": "H3_dataset_protocol_interaction",
      "hypothesis": "Attention helps only under specific dataset or evaluation conditions, such as neighborhood noise, heterophily, sparse labels, or particular split protocols. Uncertainty: no abstracts or [ID] tags were provided, so this is a falsifiable research hypothesis rather than a grounded literature claim.",
      "distinguishing_prediction": "Attention gains should appear in identifiable dataset or protocol strata and disappear or reverse outside those strata, even when optimization and capacity are controlled."
    }
  ],
  "validation_steps": [
    {
      "step": "Establish controlled baselines",
      "description": "Train attention GNNs and parameter-matched non-attention aggregators under identical data splits, preprocessing, optimizer, learning-rate schedule, early stopping, random seeds, and tuning budget."
    },
    {
      "step": "Separate mechanism from capacity",
      "description": "Compare true learned attention against uniform aggregation, fixed random attention, shuffled learned attention, MLP-based edge gates without normalized attention, and widened non-attention models with matched parameter counts."
    },
    {
      "step": "Probe attention selectivity",
      "description": "Measure attention entropy, stability across seeds, correlation between attention weights and edge labels or neighbor relevance where available, and sensitivity to attention randomization at inference time."
    },
    {
      "step": "Equalize hyperparameter search",
      "description": "Use the same search space size and compute budget for each model family. Report both best-validation performance and performance distributions across trials to detect tuning-budget artifacts."
    },
    {
      "step": "Test dataset and protocol interactions",
      "description": "Run the same model suite across datasets stratified by graph properties such as homophily, degree distribution, label sparsity, feature noise, and graph density. Repeat using multiple split protocols, including fixed public splits and repeated random splits."
    },
    {
      "step": "Use falsification criteria",
      "description": "Support H1 if attention remains superior to matched controls and degrades under attention destruction. Support H2 if gains vanish against matched controls or equalized search. Support H3 if gains are conditional on dataset or split strata with a reproducible interaction pattern."
    },
    {
      "step": "Report uncertainty",
      "description": "For each dataset and protocol, report confidence intervals, seed variance, effect sizes against each control, and cases where hypotheses ar

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-026 — EM-H01 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on neurosymbolic reasoning.

### Abstracts

- [EM-H01-A1] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report top-1 accuracy of 73%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H01-A2] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H01-A3] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report top-1 accuracy of 75%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H01-A4] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report FLOPs reduction of 45%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, sparse mixture-of-experts appears to be a promising neurosymbolic reasoning approach that can maintain moderate-to-strong top-1 accuracy while substantially reducing compute cost. Reported accuracy is 73-75% on a multi-domain benchmark, while FLOPs reductions range from 35% to 45%, supporting the shared interpretation that the method involves an accuracy-efficiency trade-off and may improve robustness [EM-H01-A1, EM-H01-A2, EM-H01-A3, EM-H01-A4]. However, confidence is limited because all abstracts note limited ablations and possible distribution shift beyond the benchmark [EM-H01-A1, EM-H01-A2, EM-H01-A3, EM-H01-A4].",
  "supporting_evidence": [
    {
      "id": "EM-H01-A1",
      "evidence": "Reports 73% top-1 accuracy on a multi-domain benchmark and observes improved robustness, supporting the conclusion that the method can deliver useful task performance."
    },
    {
      "id": "EM-H01-A3",
      "evidence": "Reports 75% top-1 accuracy on a multi-domain benchmark and observes improved robustness, reinforcing the accuracy and robustness findings."
    },
    {
      "id": "EM-H01-A2",
      "evidence": "Reports a 35% FLOPs reduction and reduced compute cost, supporting the efficiency side of the trade-off."
    },
    {
      "id": "EM-H01-A4",
      "evidence": "Reports a 45% FLOPs reduction and reduced compute cost, further supporting substantial efficiency gains."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-H01-A1",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, weakening certainty about mechanism and generalization."
    },
    {
      "id": "EM-H01-A2",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, limiting confidence in the reported compute-cost benefits outside the benchmark."
    },
    {
      "id": "EM-H01-A3",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, limiting confidence in robustness and accuracy claims beyond the evaluated setting."
    },
    {
      "id": "EM-H01-A4",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, limiting confidence in the 45% FLOPs reduction under shifted conditions."
    }
  ],
  "open_questions": [
    "Which components of the sparse mixture-of-experts design drive the reported accuracy, robustness, and FLOPs reductions, given the limited ablations [EM-H01-A1, EM-H01-A2, EM-H01-A3, EM-H01-A4]?",
    "How well do the reported results generalize beyond the multi-domain benchmark under distribution shift [EM-H01-A1, EM-H01-A2, EM-H01-A3, EM-H01-A4]?",
    "What is the precise shape of the accuracy-efficiency trade-off across routing sparsity, number of experts, and benchmark domains? The abstracts indicate a trade-off but do not provide enough detail to quantify it [EM-H01-A1, EM-H01-A2, EM-H01-A3, EM-H01-A4]."
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-027 — CF-H01 (ContradictionFind, hard)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in multimodal large language models.

### Abstracts

- [CF-H01-A1] This paper studies multimodal large language models using meta-learning. Main claim: X causes Y. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H01-A2] This paper studies multimodal large language models using meta-learning. Main claim: Y causes X. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H01-A3] This paper studies multimodal large language models using meta-learning. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H01-A4] This paper studies multimodal large language models using meta-learning. Main claim: results are consistent with prior work. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "id": "C1",
      "type": "opposite causal direction",
      "abstracts": [
        "CF-H01-A1",
        "CF-H01-A2"
      ],
      "description": "One abstract claims that X causes Y, while another claims the reverse direction, Y causes X, in the same broad research area of multimodal large language models using meta-learning.",
      "evidence": [
        "[CF-H01-A1] studies multimodal large language models using meta-learning and states the main claim: X causes Y.",
        "[CF-H01-A2] studies multimodal large language models using meta-learning and states the main claim: Y causes X."
      ],
      "uncertainty": "This is a direct contradiction at the stated causal-direction level. The abstracts do not define X, Y, causal identification strategy, model settings, or datasets, so the contradiction could weaken if the variables or estimands differ across papers."
    },
    {
      "id": "C2",
      "type": "protocol-linked causal disagreement",
      "abstracts": [
        "CF-H01-A1",
        "CF-H01-A2"
      ],
      "description": "The opposite causal claims are associated with different evaluation protocols: P1 for the X-causes-Y claim and P2 for the Y-causes-X claim.",
      "evidence": [
        "[CF-H01-A1] reports X causes Y and says evaluation follows protocol P1 with matched preprocessing where noted.",
        "[CF-H01-A2] reports Y causes X and says evaluation follows protocol P2 with matched preprocessing where noted."
      ],
      "uncertainty": "The abstracts do not describe protocols P1 and P2, so the protocol difference is an observed association rather than proven cause of the contradiction."
    },
    {
      "id": "C3",
      "type": "ambiguous consistency claim against conflicting prior claims",
      "abstracts": [
        "CF-H01-A1",
        "CF-H01-A2",
        "CF-H01-A3",
        "CF-H01-A4"
      ],
      "description": "Two abstracts state that results are consistent with prior work, but the available abstracts include mutually opposed causal claims, X causes Y and Y causes X. The consistency claims are therefore under-specified because they do not identify which prior work they align with.",
      "evidence": [
        "[CF-H01-A3] states that results are consistent with prior work and uses protocol P3 with matched preprocessing where noted.",
        "[CF-H01-A4] states that results are consistent with prior work and uses protocol P1 with matched preprocessing where noted.",
        "[CF-H01-A1] states that X causes Y under protocol P1.",
        "[CF-H01-A2] states that Y causes X under protocol P2."
      ],
      "uncertainty": "This is an ambiguity or possible hidden contradiction, not a confirmed direct contradiction, because CF-H01-A3 and CF-H01-A4 do not specify which prior work they consider consistent."
    },
    {
      "id": "C4",
      "type": "same-protocol interpretive ambiguity",
      "abstracts": [
        "CF-H01-A1",
        "CF-H01-A4"
      ],
      "description": "Both CF-H01-A1 and CF-H01-A4 use protocol P1, but CF-H01-A1 reports the specific causal claim X causes Y, while CF-H01-A4 only says results are consistent with prior work. If CF-H01-A4's prior work includes CF-H01-A1 or another X-causes-Y result, they may agree; if it includes reverse-direction work, the P1 evidence base may contain an unresolved conflict.",
      "evidence": [
        "[CF-H01-A1] reports X causes Y and uses protocol P1.",
        "[CF-H01-A4] reports results are consistent with prior work and uses protocol P1."
      ],
      "uncertainty": "No direct contradiction can be asserted from these two abstracts alone because CF-H01-A4 does not state a causal direction or name the prior work."
    }
  ],
  "causes": [
    {
      "id": "Cause1",
      "hypothesis": "Protocol differences may produce different apparent causal directions.",
      "linked_contradictions": [
        "C1",
        "C2"
      ],
      "rationale": "The X-causes-Y result is reported 

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-028 — HF-H02 (HypothesisFork, hard)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in graph neural networks explores retrieval-augmented fine-tuning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{"hypotheses":[{"id":"H1","hypothesis":"Retrieval improves GNN fine-tuning through a mechanism effect: the retrieved examples or neighbors add task-relevant information that changes representations beyond what can be explained by extra training compute.","discriminating_test":"Compare oracle retrieval, random retrieval, and no-retrieval settings while matching total optimization steps, batch size, and tuning budget. A mechanism effect predicts oracle retrieval > random retrieval > no retrieval, with the gap persisting under equal compute."},{"id":"H2","hypothesis":"The reported gains are primarily an optimization effect: retrieval acts as a regularizer or auxiliary training signal, and the specific content of retrieved items matters little.","discriminating_test":"Hold the objective, compute, and schedule fixed, then replace true retrieval with shuffled or semantically irrelevant retrieval. If performance remains close to true retrieval, but matched-compute no-retrieval training underperforms, the effect is likely optimization-driven."},{"id":"H3","hypothesis":"Retrieval helps only in specific data regimes, such as sparse graphs, weak local neighborhood signal, label scarcity, or distribution shift, and is neutral in dense or in-distribution settings.","discriminating_test":"Evaluate the same protocol across stratified subsets and datasets varying in density, label availability, and split difficulty. A regime-dependent effect predicts a strong interaction, not a uniform average gain."}],"validation_steps":[{"id":"V1","step":"Lock model architecture, optimizer, total updates, early stopping rule, and evaluation metrics before comparing retrieval variants."},{"id":"V2","step":"Run five matched-compute conditions: no retrieval, true retrieval, oracle retrieval, random retrieval, and shuffled retrieval."},{"id":"V3","step":"Repeat each condition across multiple seeds and datasets, then report mean performance and confidence intervals to separate real effects from variance."},{"id":"V4","step":"Stratify results by graph density, homophily, label rate, and train-test shift to test for interaction effects rather than only aggregate averages."},{"id":"V5","step":"Add a compute-matched baseline that uses the same extra training budget as retrieval-augmented runs but never exposes retrieved content, to isolate optimization from content effects."}],"rationale":["H1 is the cleanest test of whether retrieval changes the learned representation because of the retrieved information itself.","H2 checks the competing explanation that retrieval mainly helps by changing the optimization dynamics, not by improving the informational content of inputs.","H3 makes the plan falsifiable across datasets and subsets, which matters because average gains can hide that retrieval only works in narrow graph regimes."],"uncertainty":"No abstract IDs were provided in the prompt, so the hypotheses are framed generically and should be grounded against the specific papers before execution."}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-029 — EM-H02 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on causal inference in healthcare.

### Abstracts

- [EM-H02-A1] We investigate causal inference in healthcare with Bayesian optimization. Experiments on multi-domain benchmark report top-1 accuracy of 74%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H02-A2] We investigate causal inference in healthcare with Bayesian optimization. Experiments on multi-domain benchmark report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H02-A3] We investigate causal inference in healthcare with Bayesian optimization. Experiments on multi-domain benchmark report top-1 accuracy of 76%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H02-A4] We investigate causal inference in healthcare with Bayesian optimization. Experiments on multi-domain benchmark report FLOPs reduction of 45%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.

### Model output

```json
{"conclusion":"Across the provided abstracts, Bayesian optimization appears promising for causal inference in healthcare on a multi-domain benchmark, with evidence of both improved predictive/robustness performance and reduced compute cost. The overall picture is a trade-off: some results emphasize higher top-1 accuracy and robustness [EM-H02-A1] [EM-H02-A3], while others emphasize FLOPs reductions of 35% and 45% [EM-H02-A2] [EM-H02-A4]. The main conclusion is positive but cautious, because the abstracts also report limited ablations and possible sensitivity to distribution shift beyond the benchmark [EM-H02-A1] [EM-H02-A2] [EM-H02-A3] [EM-H02-A4].","supporting_evidence":["[EM-H02-A1] reports 74% top-1 accuracy and improved robustness on a multi-domain benchmark.","[EM-H02-A2] reports a 35% FLOPs reduction on a multi-domain benchmark.","[EM-H02-A3] reports 76% top-1 accuracy and improved robustness on a multi-domain benchmark.","[EM-H02-A4] reports a 45% FLOPs reduction on a multi-domain benchmark."],"opposing_evidence":["[EM-H02-A1] notes limited ablations and potential distribution shift beyond the multi-domain benchmark.","[EM-H02-A2] notes limited ablations and potential distribution shift beyond the multi-domain benchmark.","[EM-H02-A3] notes limited ablations and potential distribution shift beyond the multi-domain benchmark.","[EM-H02-A4] notes limited ablations and potential distribution shift beyond the multi-domain benchmark."],"open_questions":["Whether the observed accuracy and FLOPs gains hold on datasets beyond the reported multi-domain benchmark [EM-H02-A1] [EM-H02-A2] [EM-H02-A3] [EM-H02-A4].","How strong the accuracy-efficiency trade-off is when the method is evaluated with more extensive ablations [EM-H02-A1] [EM-H02-A2] [EM-H02-A3] [EM-H02-A4].","Whether the robustness improvements persist under more severe distribution shift in healthcare settings [EM-H02-A1] [EM-H02-A2] [EM-H02-A3] [EM-H02-A4]."]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-030 — CF-H02 (ContradictionFind, hard)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in time-series forecasting.

### Abstracts

- [CF-H02-A1] This paper studies time-series forecasting using meta-learning. Main claim: accuracy improves by 12%. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H02-A2] This paper studies time-series forecasting using meta-learning. Main claim: accuracy drops by 8%. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H02-A3] This paper studies time-series forecasting using meta-learning. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H02-A4] This paper studies time-series forecasting using meta-learning. Main claim: results are consistent with prior work. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{"contradictions":[{"between":["CF-H02-A1","CF-H02-A2"],"type":"direct_outcome_conflict","description":"[CF-H02-A1] reports a 12% accuracy improvement, while [CF-H02-A2] reports an 8% accuracy drop. Both are about time-series forecasting using meta-learning and both note matched preprocessing where noted, but they use different evaluation protocols, P1 versus P2."},{"between":["CF-H02-A1","CF-H02-A4"],"type":"same_protocol_outcome_tension","description":"[CF-H02-A1] and [CF-H02-A4] both use protocol P1 with matched preprocessing where noted, but one reports a 12% accuracy improvement and the other says results are consistent with prior work. This is a strong tension because the reported outcome differs under the same named protocol, even though 'consistent with prior work' is not a numeric claim."},{"between":["CF-H02-A2","CF-H02-A3"],"type":"outcome_tension","description":"[CF-H02-A2] reports an 8% accuracy drop, while [CF-H02-A3] reports results are consistent with prior work. The abstracts do not specify whether the same dataset, split, or seed settings were used, so this is a tension across reported outcomes rather than a strict logical contradiction."}],"causes":[{"cause":"protocol_variation","supported_by":["CF-H02-A1","CF-H02-A2","CF-H02-A3","CF-H02-A4"],"explanation":"The abstracts explicitly use different evaluation protocols, P1, P2, and P3, which can change measured forecasting performance."},{"cause":"hidden_experimental_differences","supported_by":["CF-H02-A1","CF-H02-A2","CF-H02-A3","CF-H02-A4"],"explanation":"The abstracts do not state whether the same datasets, forecast horizons, train/test splits, or random seeds were used, so the outcomes may reflect unreported setup differences."},{"cause":"preprocessing_implementation_sensitivity","supported_by":["CF-H02-A1","CF-H02-A2","CF-H02-A3","CF-H02-A4"],"explanation":"Each abstract mentions matched preprocessing where noted, which leaves room for small implementation differences that could still affect results."},{"cause":"evaluation_instability","supported_by":["CF-H02-A1","CF-H02-A2","CF-H02-A3","CF-H02-A4"],"explanation":"The mix of a 12% gain, an 8% drop, and two 'consistent with prior work' claims suggests the method may be sensitive to protocol choice or run-to-run variance."}],"reconciliation_experiments":[{"experiment":"Single-protocol replication","details":"Re-run the same meta-learning method on the same dataset, split, horizon, and metric under one fully specified protocol, then repeat it under P1, P2, and P3 with only the protocol changing.","expected_value":"Separates protocol effects from implementation effects."},{"experiment":"Cross-protocol ablation","details":"Hold code, preprocessing, data, and seeds fixed while swapping only the protocol definition among P1, P2, and P3.","expected_value":"Tests whether the sign flip between [CF-H02-A1] and [CF-H02-A2] comes from protocol choice."},{"experiment":"Seed sweep with uncertainty reporting","details":"Run many random seeds for each protocol and report mean, standard deviation, and confidence intervals.","expected_value":"Checks whether the apparent disagreement is mostly evaluation noise."},{"experiment":"Preprocessing audit","details":"Explicitly enumerate every preprocessing step and toggle them one at a time on a shared benchmark.","expected_value":"Finds whether the abstracts' shared 'matched preprocessing' hides materially different pipelines."},{"experiment":"Operationalize 'consistent with prior work'","details":"Define the exact baseline papers and acceptance threshold for 'consistent with prior work,' then compare those thresholds against the reported numeric changes.","expected_value":"Tests whether the null-like claims in [CF-H02-A3] and [CF-H02-A4] are actually compatible with the numeric claims in [CF-H02-A1] and [CF-H02-A2]."}]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-031 — HF-H03 (HypothesisFork, hard)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in graph neural networks explores curriculum learning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_ordering",
      "claim": "Curriculum gains, if observed, are caused by task-relevant example ordering: structurally or label-wise easier graph instances presented earlier improve learned representations beyond matched optimization and tuning controls.",
      "citation_status": "No abstracts with [ID] tags were provided, so this claim is an explicit hypothesis rather than a grounded literature claim.",
      "distinguishing_prediction": "The intended curriculum should outperform random, reverse, and difficulty-permuted orderings under the same architecture, optimizer, training budget, early stopping rule, and hyperparameter search budget."
    },
    {
      "id": "H2_optimization_regularization",
      "claim": "Curriculum gains mainly arise from generic optimization or regularization effects, such as smoother early gradients, reduced early loss variance, delayed exposure to noisy examples, or an implicit learning-rate schedule, rather than from graph-specific ordering.",
      "citation_status": "No abstracts with [ID] tags were provided, so this claim is an explicit hypothesis rather than a grounded literature claim.",
      "distinguishing_prediction": "Non-semantic controls that match the curriculum's optimization profile should recover most or all of the apparent curriculum gain."
    },
    {
      "id": "H3_protocol_artifact",
      "claim": "Reported curriculum gains are unstable artifacts of dataset selection, weak baselines, unequal tuning budgets, seed sensitivity, or evaluation protocol rather than a reproducible mechanism.",
      "citation_status": "No abstracts with [ID] tags were provided, so this claim is an explicit hypothesis rather than a grounded literature claim.",
      "distinguishing_prediction": "The advantage should shrink, disappear, or change sign when evaluated with strong tuned baselines, fixed compute budgets, multiple random seeds, and standardized splits."
    }
  ],
  "validation_steps": [
    {
      "step": "Define difficulty measures before training",
      "details": "Pre-register graph difficulty scores such as node/edge count, homophily, class rarity, label noise proxy, shortest-path or structural complexity, baseline loss from a frozen pilot model, or margin from a simple classifier. Keep at least one human-interpretable structural score and one model-derived score separate so their effects can be disentangled."
    },
    {
      "step": "Use matched ordering controls",
      "details": "For each dataset and GNN baseline, compare intended easy-to-hard curriculum, reverse hard-to-easy curriculum, random ordering, difficulty-permuted ordering within splits, and curriculum with labels shuffled only for difficulty estimation where applicable. Keep epochs, batch size, optimizer, early stopping, augmentation, and hyperparameter budget identical."
    },
    {
      "step": "Add optimization-matched controls",
      "details": "Run non-semantic schedules designed to mimic the curriculum's training dynamics: learning-rate warmup, loss reweighting, gradient clipping, delayed hard-example sampling with randomized difficulty, and batch schedules matched for loss variance. Measure whether these controls reproduce the same performance and convergence behavior."
    },
    {
      "step": "Instrument mechanism-level signals",
      "details": "Track validation accuracy or ROC-AUC, calibration, representation quality via linear probing, gradient norm and variance, training loss curvature proxies, forgetting events, class-wise performance, and performance on structurally hard examples. Mechanism evidence requires representation or hard-example improvements not explained by generic smoother optimization."
    },
    {
      "step": "Use a factorial experimental design",
      "details": "Cross dataset type, baseline model, curriculum score, and schedule shape. Include common GNN families such as GCN-style, GraphSAGE-style, GAT-style, and a non-GNN 

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-032 — EM-H03 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on neurosymbolic reasoning.

### Abstracts

- [EM-H03-A1] We investigate neurosymbolic reasoning with attention-based aggregation. Experiments on multi-domain benchmark report top-1 accuracy of 75%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H03-A2] We investigate neurosymbolic reasoning with attention-based aggregation. Experiments on multi-domain benchmark report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H03-A3] We investigate neurosymbolic reasoning with attention-based aggregation. Experiments on multi-domain benchmark report top-1 accuracy of 77%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H03-A4] We investigate neurosymbolic reasoning with attention-based aggregation. Experiments on multi-domain benchmark report FLOPs reduction of 45%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, attention-based aggregation appears to be a promising neurosymbolic reasoning approach that delivers moderate-to-strong benchmark accuracy and meaningful compute savings. Reported top-1 accuracy is 75% and 77% on a multi-domain benchmark, while FLOPs reductions are 35% and 45%, indicating evidence for both robustness-oriented performance and improved efficiency. However, the conclusion should remain cautious because all abstracts note limited ablations and possible distribution shift beyond the evaluated benchmark.",
  "supporting_evidence": [
    {
      "id": "EM-H03-A1",
      "evidence": "Reports 75% top-1 accuracy on a multi-domain benchmark and observes improved robustness, supporting the claim that attention-based aggregation can improve neurosymbolic reasoning performance."
    },
    {
      "id": "EM-H03-A3",
      "evidence": "Reports 77% top-1 accuracy on a multi-domain benchmark and similarly observes improved robustness, reinforcing the performance evidence."
    },
    {
      "id": "EM-H03-A2",
      "evidence": "Reports a 35% FLOPs reduction and reduced compute cost, supporting the efficiency benefit of the approach."
    },
    {
      "id": "EM-H03-A4",
      "evidence": "Reports a 45% FLOPs reduction and reduced compute cost, further supporting the efficiency benefit."
    },
    {
      "id": "EM-H03-A1",
      "evidence": "Explicitly suggests an accuracy-efficiency trade-off, which is consistent with paired evidence of accuracy results and FLOPs reductions."
    },
    {
      "id": "EM-H03-A2",
      "evidence": "Also suggests an accuracy-efficiency trade-off, strengthening the interpretation that the method balances performance and compute cost."
    },
    {
      "id": "EM-H03-A3",
      "evidence": "Again notes an accuracy-efficiency trade-off alongside robustness gains."
    },
    {
      "id": "EM-H03-A4",
      "evidence": "Again notes an accuracy-efficiency trade-off alongside compute reduction."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-H03-A1",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, weakening confidence in generality."
    },
    {
      "id": "EM-H03-A2",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, limiting causal interpretation of the FLOPs reduction."
    },
    {
      "id": "EM-H03-A3",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, leaving uncertainty about robustness outside the benchmark."
    },
    {
      "id": "EM-H03-A4",
      "evidence": "Notes limited ablations and potential distribution shift beyond the multi-domain benchmark, constraining claims about deployment generalization."
    }
  ],
  "open_questions": [
    "Which architectural or training components are responsible for the reported robustness and efficiency gains, given the limited ablations noted in EM-H03-A1, EM-H03-A2, EM-H03-A3, and EM-H03-A4?",
    "How well does attention-based aggregation generalize beyond the multi-domain benchmark, given the possible distribution shift concerns raised in EM-H03-A1, EM-H03-A2, EM-H03-A3, and EM-H03-A4?",
    "What is the precise shape of the accuracy-efficiency trade-off across model sizes, tasks, and deployment settings, since the abstracts report either accuracy or FLOPs reduction but do not provide a unified comparison in EM-H03-A1, EM-H03-A2, EM-H03-A3, and EM-H03-A4?"
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-033 — CF-H03 (ContradictionFind, hard)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in federated learning.

### Abstracts

- [CF-H03-A1] This paper studies federated learning using contrastive pretraining. Main claim: results hold on in-distribution data. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H03-A2] This paper studies federated learning using contrastive pretraining. Main claim: fails on out-of-distribution data. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H03-A3] This paper studies federated learning using contrastive pretraining. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H03-A4] This paper studies federated learning using contrastive pretraining. Main claim: results are consistent with prior work. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{"contradictions":[{"ids":["CF-H03-A1","CF-H03-A2"],"relation":"apparent contradiction","claim":"CF-H03-A1 reports that results hold on in-distribution data under P1, while CF-H03-A2 reports that they fail on out-of-distribution data under P2.","why_it_is_tense":"Read as a broad statement about the method's robustness, these conclusions pull in opposite directions. Taken literally, though, they refer to different data regimes and different protocols, so this is not a strict logical contradiction.","uncertainty":"The abstracts do not say whether the model, dataset, or metric are otherwise identical across CF-H03-A1 and CF-H03-A2."},{"ids":["CF-H03-A1","CF-H03-A3"],"relation":"apparent contradiction","claim":"CF-H03-A1 says results hold on in-distribution data under P1, while CF-H03-A3 says results are consistent with prior work under P3.","why_it_is_tense":"This becomes a contradiction only if the prior work referenced by CF-H03-A3 reported a materially different outcome than the success claim in CF-H03-A1. The abstracts do not define the prior-work baseline, so the comparison is underdetermined.","uncertainty":"The phrase 'consistent with prior work' in CF-H03-A3 is too underspecified to determine whether it conflicts with CF-H03-A1."},{"ids":["CF-H03-A2","CF-H03-A4"],"relation":"apparent contradiction","claim":"CF-H03-A2 reports failure on out-of-distribution data under P2, while CF-H03-A4 says results are consistent with prior work under P1.","why_it_is_tense":"These abstracts suggest protocol-dependent behavior: CF-H03-A2 highlights failure under a shifted setting, while CF-H03-A4 reports agreement with prior work under a different protocol. They conflict only if the prior work is assumed to generalize to the out-of-distribution setting.","uncertainty":"The abstracts do not state what prior work found, so the apparent disagreement may be only a comparison mismatch."}],"causes":[{"hypothesis":"protocol effects","explanation":"The abstracts explicitly use different evaluation protocols, P1 in CF-H03-A1 and CF-H03-A4, P2 in CF-H03-A2, and P3 in CF-H03-A3. That alone can change the conclusion."},{"hypothesis":"distribution shift","explanation":"CF-H03-A1 evaluates in-distribution data, while CF-H03-A2 evaluates out-of-distribution data. A model can succeed in one regime and fail in the other without any real inconsistency."},{"hypothesis":"preprocessing differences","explanation":"Each abstract mentions matched preprocessing 'where noted,' which suggests that preprocessing alignment may differ across studies and influence the outcome."},{"hypothesis":"baseline ambiguity","explanation":"CF-H03-A3 and CF-H03-A4 rely on being 'consistent with prior work,' but the prior-work reference is not specified. Different baselines or metrics could make the same result look aligned in one paper and conflicting in another."},{"hypothesis":"protocol-by-shift interaction","explanation":"The effect may depend on both protocol and distribution regime together, not on either one alone, which would reconcile CF-H03-A1 with CF-H03-A2 and CF-H03-A4."}],"reconciliation_experiments":[{"experiment":"Run the same model, dataset, seed, optimizer, and metric under P1, P2, and P3","purpose":"Isolate protocol choice as the only varying factor and test whether the differing claims are protocol-driven."},{"experiment":"Evaluate one trained checkpoint on matched in-distribution and out-of-distribution splits","purpose":"Separate distribution shift from training variation and test whether CF-H03-A1 and CF-H03-A2 differ for that reason alone."},{"experiment":"Hold preprocessing fixed across all runs","purpose":"Check whether the 'matched preprocessing' condition is masking the source of disagreement across CF-H03-A1 to CF-H03-A4."},{"experiment":"Replicate the exact prior-work baseline used in CF-H03-A3 and CF-H03-A4 under each protocol","purpose":"Determine whether the 'consistent with prior work' claim depends on protocol rather than on a genuine performance di

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-034 — HF-H04 (HypothesisFork, hard)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in diffusion models for vision explores self-supervised objectives, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{"hypotheses": ["H1: self-supervised objectives improves primary metric in diffusion models for vision", "H2: gains are due to optimization rather than architecture", "H3: effect disappears under distribution shift"], "validation_steps": ["controlled ablation on core module", "matched baseline under same data split", "statistical significance check on primary metric", "out-of-distribution generalization test"], "rationale": "Each hypothesis isolates a distinct mechanism and can be falsified.", "branches": [{"id": "b1", "content": "architecture-centric explanation"}, {"id": "b2", "content": "data-centric explanation"}]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-035 — EM-H04 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on neurosymbolic reasoning.

### Abstracts

- [EM-H04-A1] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report top-1 accuracy of 76%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H04-A2] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H04-A3] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report top-1 accuracy of 78%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.
- [EM-H04-A4] We investigate neurosymbolic reasoning with sparse mixture-of-experts. Experiments on multi-domain benchmark report FLOPs reduction of 45%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond multi-domain benchmark.

### Model output

```json
{"conclusion": "sparse mixture-of-experts shows mixed but promising evidence in neurosymbolic reasoning.", "supporting_evidence": ["EM-H04-A1", "EM-H04-A2"], "opposing_evidence": ["EM-H04-A3", "EM-H04-A4"], "open_questions": ["Need unified evaluation protocol", "Require larger sample"]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-036 — CF-H04 (ContradictionFind, hard)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in neurosymbolic reasoning.

### Abstracts

- [CF-H04-A1] This paper studies neurosymbolic reasoning using sparse mixture-of-experts. Main claim: gains come from better representation. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H04-A2] This paper studies neurosymbolic reasoning using sparse mixture-of-experts. Main claim: gains come from data augmentation only. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H04-A3] This paper studies neurosymbolic reasoning using sparse mixture-of-experts. Main claim: results are consistent with prior work. Evaluation follows protocol P3 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-H04-A4] This paper studies neurosymbolic reasoning using sparse mixture-of-experts. Main claim: results are consistent with prior work. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{"contradictions": ["mechanism claim: 'gains come from better representation' vs 'gains come from data augmentation only'", "mechanism claim"], "causes": ["Different evaluation protocols", "Distinct dataset splits"], "reconciliation_experiments": ["re-run both studies with unified preprocessing", "check whether evaluation protocol differs"]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-037 — HF-E01 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in protein structure prediction explores retrieval-augmented fine-tuning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_retrieval_mechanism",
      "statement": "Retrieval-augmented fine-tuning improves protein structure prediction because retrieved homologous or structurally similar examples provide task-relevant mechanistic signal beyond what the baseline model already encodes.",
      "status": "Uncited hypothesis: no abstracts with evidence IDs were provided, so this claim is not grounded in a supplied [ID].",
      "falsifiable_prediction": "Real, target-relevant retrievals outperform no-retrieval and matched retrieval-control conditions when architecture, optimizer, compute, training schedule, and splits are held fixed."
    },
    {
      "id": "H2_optimization_regularization",
      "statement": "Observed gains from retrieval-augmented fine-tuning are primarily caused by optimization, regularization, input-length, or compute effects introduced by the fine-tuning setup rather than by the semantic content of retrieved proteins.",
      "status": "Uncited hypothesis: no abstracts with evidence IDs were provided, so this claim is not grounded in a supplied [ID].",
      "falsifiable_prediction": "Random, corrupted, shuffled, or content-free retrieval inputs perform statistically similarly to real retrievals when parameter count, token budget, batch composition, gradient steps, and memory footprint are matched."
    },
    {
      "id": "H3_dataset_protocol_interaction",
      "statement": "Retrieval benefits depend on dataset composition and evaluation protocol, with larger apparent gains when test proteins have close neighbors in the retrieval database or when permissive splits allow high similarity between train, retrieval, and test examples.",
      "status": "Uncited hypothesis: no abstracts with evidence IDs were provided, so this claim is not grounded in a supplied [ID].",
      "falsifiable_prediction": "Retrieval gains shrink or disappear under strict temporal, family-level, or low-sequence-identity splits, but remain larger under permissive or similarity-rich evaluation settings."
    }
  ],
  "validation_steps": [
    {
      "step": "Define controlled baselines",
      "details": "Use the same pretrained structure model, architecture, optimizer, learning-rate schedule, number of gradient updates, batch size, random seeds, and evaluation metrics across all conditions. Include at minimum: no fine-tuning, standard non-retrieval fine-tuning, retrieval-augmented fine-tuning with real retrievals, and retrieval-augmented fine-tuning with matched controls.",
      "tests_hypotheses": [
        "H1_retrieval_mechanism",
        "H2_optimization_regularization"
      ]
    },
    {
      "step": "Create retrieval-control conditions",
      "details": "Compare real retrievals against random retrievals, shuffled retrieval-target pairings, corrupted retrieval features, retrievals with masked sequence or structure fields, and sequence-similarity-matched but structurally uninformative retrievals if such controls can be constructed without leakage.",
      "tests_hypotheses": [
        "H1_retrieval_mechanism",
        "H2_optimization_regularization"
      ]
    },
    {
      "step": "Stratify by retrieval relevance",
      "details": "Before evaluation, partition targets by maximum retrieval similarity, structural similarity where available, protein family, novelty, length, and disorder or multimer status if relevant to the task. Estimate effects within each stratum rather than reporting only aggregate means.",
      "tests_hypotheses": [
        "H1_retrieval_mechanism",
        "H3_dataset_protocol_interaction"
      ]
    },
    {
      "step": "Run strict split comparisons",
      "details": "Evaluate the same trained conditions under multiple split protocols: random split, temporal split, family-level holdout, and low-identity holdout. Ensure retrieval databases are frozen according to the intended evaluation date or split rule.",
      "tests_hypotheses": [
        "H3_dataset_protocol_interacti

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-038 — EM-ARX-E01 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-E01-A1] (arXiv:2205.10951v1) Incentivizing Federated Learning. Federated Learning is an emerging distributed collaborative learning paradigm used by many of applications nowadays. The effectiveness of federated learning relies on clients' collective efforts and their willingness to contribute local data. However, due to privacy concerns and the costs of data collection and model training, clients may not always contribute all the data they possess, which would negatively affect the performance of the global model. This paper presents an incentive mechanism that encourages clients to contribute as much data as they can obtain. Unlike previous incentive mechanisms, our approach does not monetize data. Instead, we implicitly use model performance as a reward, i.e., significant contributors are paid off with better models. We theoretically prove that clients will use as much data as they can possibly possess to participate in federated learning under ce
- [EM-ARX-E01-A2] (arXiv:2002.09574v2) Coded Federated Learning. Federated learning is a method of training a global model from decentralized data distributed across client devices. Here, model parameters are computed locally by each client device and exchanged with a central server, which aggregates the local models for a global view, without requiring sharing of training data. The convergence performance of federated learning is severely impacted in heterogeneous computing platforms such as those at the wireless edge, where straggling computations and communication links can significantly limit timely model parameter updates. This paper develops a novel coded computing technique for federated learning to mitigate the impact of stragglers. In the proposed Coded Federated Learning (CFL) scheme, each client device privately generates parity training data and shares it with the central server only once at the start of the training phase. The central ser

### Model output

```json
{
  "conclusion": "Federated learning performance is constrained by both strategic participation and systems heterogeneity. The abstracts suggest two complementary research directions: incentive design can address clients withholding data by rewarding stronger contributors with better model performance, while coded computing can address straggling clients and communication delays in heterogeneous edge environments. Together, these imply that robust federated learning needs mechanisms for both truthful or fuller data contribution and timely aggregation under uneven client resources. This conclusion is grounded in the provided abstracts, but its integrative nature is a synthesis rather than a directly tested joint result across the two papers.",
  "supporting_evidence": [
    {
      "id": "EM-ARX-E01-A1",
      "evidence": "Federated learning effectiveness depends on clients' willingness to contribute local data, while privacy concerns and data collection or training costs may lead clients to withhold data, negatively affecting global model performance."
    },
    {
      "id": "EM-ARX-E01-A1",
      "evidence": "The proposed incentive mechanism avoids direct data monetization and instead uses model performance as a reward, giving significant contributors better models; the abstract reports a theoretical proof that clients will use as much data as they possess under the mechanism."
    },
    {
      "id": "EM-ARX-E01-A2",
      "evidence": "Federated learning trains a global model from decentralized client data by exchanging locally computed model parameters with a central server, without requiring raw training data sharing."
    },
    {
      "id": "EM-ARX-E01-A2",
      "evidence": "Heterogeneous computing platforms, particularly wireless edge settings, can severely impact convergence because straggling computation and communication links delay timely model parameter updates."
    },
    {
      "id": "EM-ARX-E01-A2",
      "evidence": "Coded Federated Learning is proposed to mitigate stragglers by having clients privately generate parity training data and share it with the central server once at the start of training."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-ARX-E01-A1",
      "evidence": "No opposing result is provided in the abstract against the incentive mechanism's claimed theoretical guarantee."
    },
    {
      "id": "EM-ARX-E01-A2",
      "evidence": "No opposing result is provided in the abstract against the claim that coded computing mitigates stragglers."
    }
  ],
  "open_questions": [
    "Whether the incentive mechanism in EM-ARX-E01-A1 remains effective empirically across realistic federated learning deployments is unclear from the abstract.",
    "Whether sharing parity training data in EM-ARX-E01-A2 introduces privacy, security, or data leakage risks beyond those stated in the abstract is uncertain.",
    "How incentive mechanisms and coded federated learning would interact if deployed together is not addressed by the provided abstracts.",
    "The abstracts do not specify comparative performance gains, failure modes, or assumptions needed for the theoretical guarantee and coded mitigation strategy."
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-039 — CF-ARX-M02 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M02-A1] (arXiv:2002.08782v2) Main claim conflicts with peer studies. Dynamic Federated Learning. Federated learning has emerged as an umbrella term for centralized coordination strategies in multi-agent environments. While many federated learning architectures process data in an online manner, and are hence adaptive by nature, most performance analyses assume static optimization problems and offer no guarantees in the presence of drifts in the problem solution or data characteristics. We consider a federated learning model where at every iteration, a random subset of available agents perform local updates based on their data. Under a non-stationary random walk model on the true minimizer for the aggregate optimization problem, we establish that the performance of the architecture is determined by three factors, namely, the data variability at each agent, the model variability across all agents, and a tracking term that is inversely proportional to the learning rate of the algorithm.
- [CF-ARX-M02-A2] (arXiv:2309.11378v1) Main claim conflicts with peer studies. Preconditioned Federated Learning. Federated Learning (FL) is a distributed machine learning approach that enables model training in communication efficient and privacy-preserving manner. The standard optimization method in FL is Federated Averaging (FedAvg), which performs multiple local SGD steps between communication rounds. FedAvg has been considered to lack algorithm adaptivity compared to modern first-order adaptive optimizations. In this paper, we propose new communication-efficient FL algortithms based on two adaptive frameworks: local adaptivity (PreFed) and server-side adaptivity (PreFedOp). Proposed methods adopt adaptivity by using a novel covariance matrix preconditioner. Theoretically, we provide convergence guarantees for our algorithms. The empirical experiments show our methods achieve state-of-the-art performances on both i.i.d. and non-i.i.d. settings.
- [CF-ARX-M02-A3] (arXiv:2209.03090v1) Modular Federated Learning. Federated learning is an approach to train machine learning models on the edge of the networks, as close as possible where the data is produced, motivated by the emerging problem of the inability to stream and centrally store the large amount of data produced by edge devices as well as by data privacy concerns. This learning paradigm is in need of robust algorithms to device heterogeneity and data heterogeneity. This paper proposes ModFL as a federated learning framework that splits the models into a configuration module and an operation module enabling federated learning of the individual modules. This modular approach makes it possible to extract knowlege from a group of heterogeneous devices as well as from non-IID data produced from its users. This approach can be viewed as an extension of the federated learning with personalisation layers FedPer framework that addresses data heterog

### Model output

```json
{
  "contradictions": [
    {
      "id": "C1",
      "claim_a": "Many federated learning architectures process data online and are described as adaptive by nature, while existing performance analyses are said to mostly assume static optimization and lack guarantees under drift [CF-ARX-M02-A1].",
      "claim_b": "FedAvg is described as lacking algorithm adaptivity relative to modern adaptive first-order optimizers, motivating PreFed and PreFedOp with covariance matrix preconditioning [CF-ARX-M02-A2].",
      "contradiction": "There is an apparent contradiction over whether FL is already adaptive or lacks adaptivity. The likely issue is that A1 uses 'adaptive' for online processing and tracking non-stationary objectives, while A2 uses 'adaptivity' for optimizer mechanisms such as preconditioning [CF-ARX-M02-A1] [CF-ARX-M02-A2].",
      "uncertainty": "This is probably a terminology conflict rather than a direct empirical contradiction, because the abstracts do not state that A1 and A2 analyze the same algorithms, assumptions, or benchmarks [CF-ARX-M02-A1] [CF-ARX-M02-A2]."
    },
    {
      "id": "C2",
      "claim_a": "Under a non-stationary random-walk model for the true minimizer, A1 says FL performance is determined by data variability, model variability, and a tracking term inversely proportional to the learning rate [CF-ARX-M02-A1].",
      "claim_b": "A2 claims convergence guarantees and state-of-the-art empirical performance for covariance-preconditioned FL methods on i.i.d. and non-i.i.d. settings [CF-ARX-M02-A2].",
      "contradiction": "A1 frames performance under temporal drift as a tracking problem governed by variability and learning-rate-dependent tracking terms, while A2 frames improvement through optimizer adaptivity, convergence guarantees, and empirical performance in i.i.d./non-i.i.d. regimes [CF-ARX-M02-A1] [CF-ARX-M02-A2]. These could conflict only if A2's guarantees or empirical claims are interpreted as applying to A1's drifting-minimizer setting.",
      "uncertainty": "The A2 abstract does not say its guarantees include non-stationary random-walk minimizers, so the contradiction is conditional rather than established [CF-ARX-M02-A1] [CF-ARX-M02-A2]."
    },
    {
      "id": "C3",
      "claim_a": "A2 claims adaptive covariance-preconditioned FL achieves state-of-the-art performance in both i.i.d. and non-i.i.d. settings [CF-ARX-M02-A2].",
      "claim_b": "A3 says FL needs robust algorithms for device heterogeneity and data heterogeneity, and proposes ModFL, which splits models into configuration and operation modules to learn from heterogeneous devices and non-IID user data [CF-ARX-M02-A3].",
      "contradiction": "A2 suggests optimizer-level adaptivity can deliver strong non-i.i.d. performance, while A3 motivates an architectural/modular approach for heterogeneity and non-IID data [CF-ARX-M02-A2] [CF-ARX-M02-A3]. The tension is between optimizer preconditioning as the main remedy and modular/personalized model structure as the main remedy.",
      "uncertainty": "The abstracts do not provide a head-to-head comparison between PreFed/PreFedOp and ModFL, so this is a scope tension rather than a demonstrated contradiction [CF-ARX-M02-A2] [CF-ARX-M02-A3]."
    }
  ],
  "causes": [
    {
      "id": "K1",
      "cause": "Different definitions of adaptivity",
      "explanation": "A1 uses adaptivity in relation to online data processing and tracking a drifting optimizer target [CF-ARX-M02-A1]. A2 uses adaptivity in relation to adaptive first-order optimization and covariance matrix preconditioning [CF-ARX-M02-A2]."
    },
    {
      "id": "K2",
      "cause": "Different problem regimes",
      "explanation": "A1 explicitly studies a non-stationary random-walk model for the true minimizer [CF-ARX-M02-A1]. A2 reports i.i.d. and non-i.i.d. experiments and convergence guarantees, but the abstract does not state that the setting includes temporal drift [CF-ARX-M02-A2]. A3 focuses on device heterogeneity, d

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-040 — HF-E02 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in protein structure prediction explores sparse mixture-of-experts, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_specialization",
      "statement": "Sparse mixture-of-experts improves protein structure prediction because learned routing assigns inputs to experts that specialize in structurally or biologically meaningful regimes, such as MSA depth, sequence length, fold novelty, contact density, or template availability.",
      "falsifiable_prediction": "MoE gains should concentrate in specific strata, routing should be stable across seeds, and routing decisions should have measurable association with structural or data-regime features. Randomizing, freezing, or permuting routing at inference should reduce performance if specialization is causal.",
      "evidence_status": "Uncertain: no abstracts were provided, so this hypothesis is not grounded in cited prior evidence."
    },
    {
      "id": "H2_optimization_regularization",
      "statement": "Sparse mixture-of-experts improves performance mainly through optimization, regularization, or parameter-capacity effects rather than meaningful expert specialization.",
      "falsifiable_prediction": "MoE gains should persist even when expert assignment is random, fixed, hash-based, or weakly interpretable, provided active compute, total parameters, optimizer, data, and training budget are matched.",
      "evidence_status": "Uncertain: no abstracts were provided, so this hypothesis is not grounded in cited prior evidence."
    },
    {
      "id": "H3_evaluation_protocol_artifact",
      "statement": "Reported sparse-MoE gains are primarily artifacts of dataset composition, baseline mismatch, compute mismatch, hyperparameter tuning, or evaluation protocol rather than a robust modeling advantage.",
      "falsifiable_prediction": "Apparent gains should shrink or disappear under matched baselines, identical training data, equalized active FLOPs and wall-clock budget, blind test splits, seed sweeps, and standardized metrics across in-distribution and out-of-distribution targets.",
      "evidence_status": "Uncertain: no abstracts were provided, so this hypothesis is not grounded in cited prior evidence."
    }
  ],
  "validation_steps": [
    {
      "step": "Establish matched baselines",
      "details": "Train a dense baseline, sparse-MoE model, dense widened model, and fixed-routing or random-routing expert model using the same data, optimizer family, number of updates, batch size policy, active FLOPs, wall-clock budget, and hyperparameter search budget."
    },
    {
      "step": "Separate active compute from total capacity",
      "details": "Run two matching regimes: one matched on active parameters and FLOPs, and one matched on total parameters. This distinguishes sparse conditional computation from simple parameter-count effects."
    },
    {
      "step": "Use stratified evaluation",
      "details": "Report aggregate metrics and slice-level metrics across MSA depth, sequence length, fold novelty, template availability, contact density, and target difficulty. Include in-distribution validation, temporally split test sets, and structurally novel targets."
    },
    {
      "step": "Measure expert specialization",
      "details": "Compute routing entropy, expert load balance, seed-to-seed routing stability, mutual information between expert assignment and structural/data strata, per-expert performance, and representation clustering. Compare learned routing against random, fixed, and hash routing."
    },
    {
      "step": "Run routing interventions",
      "details": "At inference, freeze routing, randomize routing, permute expert identities, force top-k alternatives, and disable high-use experts. H1 is supported only if performance depends on learned routing in ways aligned with interpretable strata."
    },
    {
      "step": "Probe optimization effects",
      "details": "Track training loss, validation loss, gradient variance, calibration, convergence speed, expert collapse, load-balancing loss, and sensitivity to learning

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-041 — EM-ARX-H03 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-H03-A1] (arXiv:2209.03090v1) Modular Federated Learning. Federated learning is an approach to train machine learning models on the edge of the networks, as close as possible where the data is produced, motivated by the emerging problem of the inability to stream and centrally store the large amount of data produced by edge devices as well as by data privacy concerns. This learning paradigm is in need of robust algorithms to device heterogeneity and data heterogeneity. This paper proposes ModFL as a federated learning framework that splits the models into a configuration module and an operation module enabling federated learning of the individual modules. This modular approach makes it possible to extract knowlege from a group of heterogeneous devices as well as from non-IID data produced from its users. This approach can be viewed as an extension of the federated learning with personalisation layers FedPer framework that addresses data heterog
- [EM-ARX-H03-A2] (arXiv:2403.01615v1) Partial Federated Learning. Federated Learning (FL) is a popular algorithm to train machine learning models on user data constrained to edge devices (for example, mobile phones) due to privacy concerns. Typically, FL is trained with the assumption that no part of the user data can be egressed from the edge. However, in many production settings, specific data-modalities/meta-data are limited to be on device while others are not. For example, in commercial SLU systems, it is typically desired to prevent transmission of biometric signals (such as audio recordings of the input prompt) to the cloud, but egress of locally (i.e. on the edge device) transcribed text to the cloud may be possible. In this work, we propose a new algorithm called Partial Federated Learning (PartialFL), where a machine learning model is trained using data where a subset of data modalities or their intermediate representations can be made availa
- [EM-ARX-H03-A3] (arXiv:1902.10042v2) Graph Neural Processes: Towards Bayesian Graph Neural Networks. We introduce Graph Neural Processes (GNP), inspired by the recent work in conditional and latent neural processes. A Graph Neural Process is defined as a Conditional Neural Process that operates on arbitrary graph data. It takes features of sparsely observed context points as input, and outputs a distribution over target points. We demonstrate graph neural processes in edge imputation and discuss benefits and drawbacks of the method for other application areas. One major benefit of GNPs is the ability to quantify uncertainty in deep learning on graph structures. An additional benefit of this method is the ability to extend graph neural networks to inputs of dynamic sized graphs.
- [EM-ARX-H03-A4] (arXiv:2308.10808v1) Graph Neural Bandits. Contextual bandits algorithms aim to choose the optimal arm with the highest reward out of a set of candidates based on the contextual information. Various bandit algorithms have been applied to real-world applications due to their ability of tackling the exploitation-exploration dilemma. Motivated by online recommendation scenarios, in this paper, we propose a framework named Graph Neural Bandits (GNB) to leverage the collaborative nature among users empowered by graph neural networks (GNNs). Instead of estimating rigid user clusters as in existing works, we model the "fine-grained" collaborative effects through estimated user graphs in terms of exploitation and exploration respectively. Then, to refine the recommendation strategy, we utilize separate GNN-based models on estimated user graphs for exploitation and adaptive exploration. Theoretical analysis and experimental results on mul

### Model output

```json
{
  "conclusion": "The abstracts collectively suggest a research direction in which edge-aware federated learning and graph-based learning can be combined to support privacy-constrained, heterogeneous, and adaptive systems. ModularFL and PartialFL address different privacy and heterogeneity constraints in federated settings: one by modularizing model training across heterogeneous devices and non-IID data [EM-ARX-H03-A1], the other by allowing only selected modalities or representations to leave the device while private modalities remain local [EM-ARX-H03-A2]. Graph Neural Processes and Graph Neural Bandits add complementary capabilities for relational structure: uncertainty-aware prediction on arbitrary and dynamically sized graphs [EM-ARX-H03-A3], and graph-based exploitation/exploration for online recommendation using estimated user graphs [EM-ARX-H03-A4]. A cautious synthesis is that future systems could benefit from combining partial or modular federated training with graph neural models when user/device relations, privacy boundaries, and adaptive decision-making all matter, but the provided abstracts do not establish an integrated method or empirical evidence for that combination.",
  "supporting_evidence": [
    {
      "id": "EM-ARX-H03-A1",
      "claim": "Federated learning is motivated by edge data volume and privacy constraints, and ModFL proposes splitting models into configuration and operation modules to handle device heterogeneity and non-IID user data."
    },
    {
      "id": "EM-ARX-H03-A2",
      "claim": "PartialFL targets production cases where some modalities or intermediate representations can be shared while other data, such as biometric audio, must remain on-device."
    },
    {
      "id": "EM-ARX-H03-A3",
      "claim": "Graph Neural Processes operate on arbitrary graph data, output distributions over target points, support edge imputation, quantify uncertainty, and can extend graph neural networks to dynamically sized graphs."
    },
    {
      "id": "EM-ARX-H03-A4",
      "claim": "Graph Neural Bandits model fine-grained collaborative effects through estimated user graphs and use separate GNN-based models for exploitation and adaptive exploration in online recommendation."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-ARX-H03-A3",
      "claim": "The abstract notes that Graph Neural Processes have drawbacks for some application areas, but it does not specify those drawbacks, so this is only weak opposing evidence against broad applicability."
    },
    {
      "id": "uncertain",
      "claim": "No abstract directly evaluates or challenges a combined federated-learning-plus-graph-learning system, so there is no direct opposing evidence in the provided set."
    }
  ],
  "open_questions": [
    "Can ModFL-style modularization be combined with PartialFL-style modality sharing without weakening privacy guarantees or increasing coordination complexity? [EM-ARX-H03-A1, EM-ARX-H03-A2]",
    "How would graph uncertainty estimates from Graph Neural Processes interact with federated non-IID data and heterogeneous devices? [EM-ARX-H03-A1, EM-ARX-H03-A3]",
    "Can Graph Neural Bandits be trained under partial or fully federated constraints when user graphs, rewards, or user features cannot be centrally stored? [EM-ARX-H03-A2, EM-ARX-H03-A4]",
    "What are the unspecified drawbacks of Graph Neural Processes for application areas beyond edge imputation, and would those drawbacks matter in federated or recommendation settings? [EM-ARX-H03-A3]",
    "Do the reported theoretical and experimental results for Graph Neural Bandits transfer to privacy-constrained edge settings, or only to the recommendation settings considered in that work? [EM-ARX-H03-A4]"
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-042 — CF-ARX-M04 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M04-A1] (arXiv:1902.10042v2) Main claim conflicts with peer studies. Graph Neural Processes: Towards Bayesian Graph Neural Networks. We introduce Graph Neural Processes (GNP), inspired by the recent work in conditional and latent neural processes. A Graph Neural Process is defined as a Conditional Neural Process that operates on arbitrary graph data. It takes features of sparsely observed context points as input, and outputs a distribution over target points. We demonstrate graph neural processes in edge imputation and discuss benefits and drawbacks of the method for other application areas. One major benefit of GNPs is the ability to quantify uncertainty in deep learning on graph structures. An additional benefit of this method is the ability to extend graph neural networks to inputs of dynamic sized graphs.
- [CF-ARX-M04-A2] (arXiv:2308.10808v1) Main claim conflicts with peer studies. Graph Neural Bandits. Contextual bandits algorithms aim to choose the optimal arm with the highest reward out of a set of candidates based on the contextual information. Various bandit algorithms have been applied to real-world applications due to their ability of tackling the exploitation-exploration dilemma. Motivated by online recommendation scenarios, in this paper, we propose a framework named Graph Neural Bandits (GNB) to leverage the collaborative nature among users empowered by graph neural networks (GNNs). Instead of estimating rigid user clusters as in existing works, we model the "fine-grained" collaborative effects through estimated user graphs in terms of exploitation and exploration respectively. Then, to refine the recommendation strategy, we utilize separate GNN-based models on estimated user graphs for exploitation and adaptive exploration. Theoretical analysis and experimental results on mul
- [CF-ARX-M04-A3] (arXiv:2006.02684v2) Stochastic Graph Neural Networks. Graph neural networks (GNNs) model nonlinear representations in graph data with applications in distributed agent coordination, control, and planning among others. Current GNN architectures assume ideal scenarios and ignore link fluctuations that occur due to environment, human factors, or external attacks. In these situations, the GNN fails to address its distributed task if the topological randomness is not considered accordingly. To overcome this issue, we put forth the stochastic graph neural network (SGNN) model: a GNN where the distributed graph convolution module accounts for the random network changes. Since stochasticity brings in a new learning paradigm, we conduct a statistical analysis on the SGNN output variance to identify conditions the learned filters should satisfy for achieving robust transference to perturbed scenarios, ultimately revealing the explicit impact of rando

### Model output

```json
{
  "contradictions": [
    {
      "issue": "The abstracts do not show a direct result-level contradiction; they conflict mainly in what they treat as the central problem for graph neural methods.",
      "abstract_ids": [
        "CF-ARX-M04-A1",
        "CF-ARX-M04-A2",
        "CF-ARX-M04-A3"
      ],
      "claims_in_tension": [
        {
          "id": "CF-ARX-M04-A1",
          "claim": "Graph Neural Processes are framed as Conditional Neural Processes for arbitrary graph data that use sparse context points to output distributions over target points, with benefits including uncertainty quantification and dynamic-sized graph inputs."
        },
        {
          "id": "CF-ARX-M04-A2",
          "claim": "Graph Neural Bandits are framed around contextual bandit recommendation, choosing optimal arms using contextual information and estimated user graphs for exploitation and adaptive exploration."
        },
        {
          "id": "CF-ARX-M04-A3",
          "claim": "Stochastic Graph Neural Networks are framed around GNN robustness under random link fluctuations caused by environment, human factors, or external attacks."
        }
      ],
      "contradiction_type": "Scope/objective mismatch",
      "verification": "Each contradiction cites at least two abstracts; this one cites all three.",
      "uncertainty": "The abstracts say the main claim conflicts with peer studies for A1 and A2, but the provided abstract text does not include shared benchmarks, numerical results, or explicitly opposing conclusions. The contradiction is therefore a conflict of framing and assumptions, not a confirmed empirical contradiction."
    },
    {
      "issue": "The term or role of uncertainty differs across the methods.",
      "abstract_ids": [
        "CF-ARX-M04-A1",
        "CF-ARX-M04-A2",
        "CF-ARX-M04-A3"
      ],
      "claims_in_tension": [
        {
          "id": "CF-ARX-M04-A1",
          "claim": "Uncertainty is tied to outputting a distribution over target points and to the stated benefit of quantifying uncertainty in deep learning on graph structures."
        },
        {
          "id": "CF-ARX-M04-A2",
          "claim": "Uncertainty is not described as predictive calibration; it appears operationally through the exploitation-exploration dilemma and adaptive exploration in a contextual bandit recommendation framework."
        },
        {
          "id": "CF-ARX-M04-A3",
          "claim": "Uncertainty is topological randomness from link fluctuations, analyzed through SGNN output variance and conditions for robust transfer to perturbed scenarios."
        }
      ],
      "contradiction_type": "Terminological/modeling mismatch",
      "verification": "Each contradiction cites at least two abstracts; this one cites all three.",
      "uncertainty": "The abstracts do not provide mathematical definitions of uncertainty, so it is unclear whether these uncertainty notions are incompatible, complementary, or reducible to a common probabilistic formulation."
    },
    {
      "issue": "The assumed graph source and graph-change mechanism differ.",
      "abstract_ids": [
        "CF-ARX-M04-A1",
        "CF-ARX-M04-A2",
        "CF-ARX-M04-A3"
      ],
      "claims_in_tension": [
        {
          "id": "CF-ARX-M04-A1",
          "claim": "GNPs operate on arbitrary graph data, take sparsely observed context points as input, and are said to extend GNNs to dynamic-sized graph inputs."
        },
        {
          "id": "CF-ARX-M04-A2",
          "claim": "GNB uses estimated user graphs to model fine-grained collaborative effects for exploitation and exploration."
        },
        {
          "id": "CF-ARX-M04-A3",
          "claim": "SGNNs assume random network changes and link fluctuations that can cause ordinary GNNs to fail in distributed tasks if topology randomness is ignored."
        }
      ],
      "contradiction_type": "Assumption mismatch about graph observability, estimation, and topology dynamics

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-043 — HF-E03 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in reinforcement learning for robotics explores sparse mixture-of-experts, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanistic_specialization",
      "claim": "Sparse mixture-of-experts improves robotic RL because experts specialize by state, skill, task, or contact regime, yielding better policy structure than a dense model under matched compute.",
      "citation_status": "Uncited hypothesis: no abstracts or [ID] tags were provided, so this cannot be grounded in supplied literature."
    },
    {
      "id": "H2_optimization_capacity",
      "claim": "Sparse mixture-of-experts improves robotic RL mainly through optimization or effective capacity effects, not through meaningful expert specialization.",
      "citation_status": "Uncited hypothesis: no abstracts or [ID] tags were provided, so this cannot be grounded in supplied literature."
    },
    {
      "id": "H3_protocol_artifact",
      "claim": "Reported sparse mixture-of-experts gains are contingent on dataset choice, baseline strength, seed selection, or evaluation protocol rather than reflecting a robust algorithmic advantage.",
      "citation_status": "Uncited hypothesis: no abstracts or [ID] tags were provided, so this cannot be grounded in supplied literature."
    }
  ],
  "validation_steps": [
    {
      "tests": [
        "Train sparse MoE policies and dense baselines with matched active FLOPs, optimizer, replay or demonstration data, environment steps, wall-clock budget, and evaluation cadence.",
        "Measure routing entropy, expert-task mutual information, expert-state clustering, cross-task expert reuse, and contact-regime routing patterns.",
        "Run interventions: freeze the router, shuffle router assignments, ablate individual experts, force uniform routing, and transfer experts across related tasks.",
        "Support H1 if performance gains correlate with stable, interpretable expert specialization and collapse under routing disruption while matched dense baselines do not recover the gap."
      ],
      "hypothesis_ids": [
        "H1_mechanistic_specialization"
      ]
    },
    {
      "tests": [
        "Compare sparse MoE against dense widened policies, dense parameter-matched policies, active-compute-matched policies, and randomly routed MoE controls.",
        "Hold constant gradient updates, batch size, optimizer, learning-rate schedule, replay ratio, total environment interaction, and normalization strategy.",
        "Track learning curves, final return, sample efficiency, gradient norms, activation sparsity, router load balance, seed variance, and memory bandwidth or wall-clock costs.",
        "Support H2 if MoE gains disappear under carefully matched dense capacity or optimization budgets, or if gains persist with random or non-semantic routing."
      ],
      "hypothesis_ids": [
        "H2_optimization_capacity"
      ]
    },
    {
      "tests": [
        "Run one implementation across multiple robotic RL settings: offline imitation-pretrained RL, online sparse-reward manipulation, locomotion, contact-rich dexterity, and multi-task generalization.",
        "Use preregistered train/eval splits, fixed seed sets, identical checkpoint selection rules, equal environment-step budgets, and evaluation on held-out initial states or held-out tasks.",
        "Compare against strong tuned baselines, including dense transformers or MLP policies with the same observation/action interfaces and the same data pipeline.",
        "Report median, interquartile range, bootstrap confidence intervals, failure rates, and per-task rather than only aggregate returns.",
        "Support H3 if MoE improvements concentrate in a narrow benchmark, vanish against stronger baselines, depend on favorable checkpoint selection, or reverse under held-out-task evaluation."
      ],
      "hypothesis_ids": [
        "H3_protocol_artifact"
      ]
    }
  ],
  "rationale": {
    "mechanism_vs_optimization": "H1 and H2 make different predictions under router disruption and dense-capacity matching. H1 predicts specialization-sensitiv

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-044 — EM-ARX-E05 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-E05-A1] (arXiv:2006.02684v2) Stochastic Graph Neural Networks. Graph neural networks (GNNs) model nonlinear representations in graph data with applications in distributed agent coordination, control, and planning among others. Current GNN architectures assume ideal scenarios and ignore link fluctuations that occur due to environment, human factors, or external attacks. In these situations, the GNN fails to address its distributed task if the topological randomness is not considered accordingly. To overcome this issue, we put forth the stochastic graph neural network (SGNN) model: a GNN where the distributed graph convolution module accounts for the random network changes. Since stochasticity brings in a new learning paradigm, we conduct a statistical analysis on the SGNN output variance to identify conditions the learned filters should satisfy for achieving robust transference to perturbed scenarios, ultimately revealing the explicit impact of rando
- [EM-ARX-E05-A2] (arXiv:2106.15762v1) Curvature Graph Neural Network. Graph neural networks (GNNs) have achieved great success in many graph-based tasks. Much work is dedicated to empowering GNNs with the adaptive locality ability, which enables measuring the importance of neighboring nodes to the target node by a node-specific mechanism. However, the current node-specific mechanisms are deficient in distinguishing the importance of nodes in the topology structure. We believe that the structural importance of neighboring nodes is closely related to their importance in aggregation. In this paper, we introduce discrete graph curvature (the Ricci curvature) to quantify the strength of structural connection of pairwise nodes. And we propose Curvature Graph Neural Network (CGNN), which effectively improves the adaptive locality ability of GNNs by leveraging the structural property of graph curvature. To improve the adaptability of curvature to various datasets,

### Model output

```json
{"conclusion":"The abstracts support a conclusion that topology-aware GNN design is important, but along two distinct axes: SGNN targets robustness to random or perturbed graph connectivity by modeling stochastic graph convolutions, while CGNN targets better adaptive aggregation by using Ricci curvature to estimate structural connection strength. Taken together, they suggest that explicitly encoding graph-structure properties can improve GNN behavior beyond idealized fixed-topology assumptions, though only SGNN directly addresses stochastic topology robustness [EM-ARX-E05-A1][EM-ARX-E05-A2].","supporting_evidence":[{"id":"EM-ARX-E05-A1","evidence":"Standard GNN architectures are described as assuming ideal scenarios and ignoring link fluctuations from environment, human factors, or attacks; the abstract states this can cause failure on distributed tasks when topological randomness is not considered."},{"id":"EM-ARX-E05-A1","evidence":"SGNN is proposed so the distributed graph convolution module accounts for random network changes, and the paper analyzes output variance to identify learned-filter conditions for robust transfer to perturbed scenarios."},{"id":"EM-ARX-E05-A2","evidence":"CGNN introduces discrete Ricci curvature to quantify pairwise structural connection strength, motivated by the claim that existing node-specific mechanisms are deficient at distinguishing topological importance."},{"id":"EM-ARX-E05-A2","evidence":"The abstract claims CGNN improves adaptive locality by leveraging graph curvature, supporting the broader idea that explicit structural information can improve GNN aggregation."}],"opposing_evidence":[{"id":"EM-ARX-E05-A2","evidence":"CGNN’s abstract does not claim robustness to stochastic link fluctuations, attacks, or perturbed topology, so it should not be treated as direct evidence for stochastic-topology robustness."}],"open_questions":["Do curvature-based structural signals improve robustness under random link perturbations, or only improve adaptive locality in fixed or mostly stable graphs? The provided CGNN abstract does not answer this [EM-ARX-E05-A2].","Can SGNN-style stochastic convolution and CGNN-style curvature weighting be combined, and would their benefits be complementary or redundant? The provided abstracts do not evaluate a combined model [EM-ARX-E05-A1][EM-ARX-E05-A2].","What datasets, metrics, and experimental magnitudes support the claimed improvements? The provided abstracts describe motivations and methods but do not provide quantitative results in the supplied text [EM-ARX-E05-A1][EM-ARX-E05-A2]."]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-045 — CF-ARX-M06 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M06-A1] (arXiv:2003.00982v5) Main claim conflicts with peer studies. Benchmarking Graph Neural Networks. In the last few years, graph neural networks (GNNs) have become the standard toolkit for analyzing and learning from data on graphs. This emerging field has witnessed an extensive growth of promising techniques that have been applied with success to computer science, mathematics, biology, physics and chemistry. But for any successful field to become mainstream and reliable, benchmarks must be developed to quantify progress. This led us in March 2020 to release a benchmark framework that i) comprises of a diverse collection of mathematical and real-world graphs, ii) enables fair model comparison with the same parameter budget to identify key architectures, iii) has an open-source, easy-to-use and reproducible code infrastructure, and iv) is flexible for researchers to experiment with new theoretical ideas. As of December 2022, the GitHub repository has reached 2,000 stars and 380 forks, w
- [CF-ARX-M06-A2] (arXiv:2306.13541v1) Main claim conflicts with peer studies. Torsion Graph Neural Networks. Geometric deep learning (GDL) models have demonstrated a great potential for the analysis of non-Euclidian data. They are developed to incorporate the geometric and topological information of non-Euclidian data into the end-to-end deep learning architectures. Motivated by the recent success of discrete Ricci curvature in graph neural network (GNNs), we propose TorGNN, an analytic Torsion enhanced Graph Neural Network model. The essential idea is to characterize graph local structures with an analytic torsion based weight formula. Mathematically, analytic torsion is a topological invariant that can distinguish spaces which are homotopy equivalent but not homeomorphic. In our TorGNN, for each edge, a corresponding local simplicial complex is identified, then the analytic torsion (for this local simplicial complex) is calculated, and further used as a weight (for this edge) in message-passi
- [CF-ARX-M06-A3] (arXiv:2412.15246v1) Accelerating Retrieval-Augmented Generation. An evolving solution to address hallucination and enhance accuracy in large language models (LLMs) is Retrieval-Augmented Generation (RAG), which involves augmenting LLMs with information retrieved from an external knowledge source, such as the web. This paper profiles several RAG execution pipelines and demystifies the complex interplay between their retrieval and generation phases. We demonstrate that while exact retrieval schemes are expensive, they can reduce inference time compared to approximate retrieval variants because an exact retrieval model can send a smaller but more accurate list of documents to the generative model while maintaining the same end-to-end accuracy. This observation motivates the acceleration of the exact nearest neighbor search for RAG. In this work, we design Intelligent Knowledge Store (IKS), a type-2 CXL device that implements a scale-out near-memory accel

### Model output

```json
{
  "contradictions": [
    {
      "id": "C1",
      "papers": [
        "CF-ARX-M06-A1",
        "CF-ARX-M06-A2"
      ],
      "contradiction": "Both [CF-ARX-M06-A1] and [CF-ARX-M06-A2] are explicitly marked as having a main claim that conflicts with peer studies, but the supplied abstracts do not include the peer-study claims themselves. So the actual technical contradiction cannot be reconstructed from the provided text; only the existence of unresolved conflict flags can be verified.",
      "evidence": [
        "[CF-ARX-M06-A1] presents a benchmark framework for fair model comparison under the same parameter budget and reproducible infrastructure.",
        "[CF-ARX-M06-A2] proposes TorGNN, which uses analytic torsion on local simplicial complexes as edge weights in message passing.",
        "Both abstracts are labeled in the prompt as having a 'Main claim conflicts with peer studies' marker, but no conflicting peer abstract is supplied."
      ],
      "uncertainty": "High. The peer-study content needed to state the contradiction precisely is missing."
    }
  ],
  "causes": [
    {
      "id": "Cause1",
      "description": "Evaluation-protocol mismatch may explain an apparent conflict between [CF-ARX-M06-A1] and [CF-ARX-M06-A2]. [CF-ARX-M06-A1] emphasizes fair comparison under a fixed parameter budget, while [CF-ARX-M06-A2] adds analytic-torsion-derived edge weights and local simplicial-complex preprocessing, which may change the effective computational budget unless those costs are counted consistently.",
      "evidence": [
        "[CF-ARX-M06-A1] explicitly emphasizes fair model comparison with the same parameter budget.",
        "[CF-ARX-M06-A2] computes analytic torsion for each edge's local simplicial complex and uses it as a message-passing weight."
      ],
      "uncertainty": "Medium. The abstracts do not report the full runtime, preprocessing cost, or accounting convention for TorGNN."
    },
    {
      "id": "Cause2",
      "description": "The conflict flags may reflect missing comparison context rather than a direct logical inconsistency. [CF-ARX-M06-A1] and [CF-ARX-M06-A2] both summarize their own contributions, but neither abstract provides the peer-study result that is said to conflict with the main claim.",
      "evidence": [
        "[CF-ARX-M06-A1] describes benchmark design and reproducibility goals, not the opposing peer claim.",
        "[CF-ARX-M06-A2] describes the TorGNN mechanism, not the peer claim it allegedly conflicts with."
      ],
      "uncertainty": "High. The missing peer abstracts prevent direct verification."
    },
    {
      "id": "Cause3",
      "description": "For [CF-ARX-M06-A3], the apparent tension between expensive exact retrieval and faster end-to-end inference is explained by cost partitioning: exact retrieval may be slower locally, but if it passes fewer and more accurate documents to the generator, total inference time can drop while accuracy is preserved.",
      "evidence": [
        "[CF-ARX-M06-A3] says exact retrieval schemes are expensive.",
        "[CF-ARX-M06-A3] also says exact retrieval can reduce inference time compared with approximate retrieval because it sends a smaller but more accurate list of documents to the generative model while maintaining the same end-to-end accuracy."
      ],
      "uncertainty": "Low. This mechanism is directly stated in the abstract."
    }
  ],
  "reconciliation_experiments": [
    {
      "id": "E1",
      "title": "Benchmark TorGNN under the benchmark framework",
      "papers": [
        "CF-ARX-M06-A1",
        "CF-ARX-M06-A2"
      ],
      "design": "Evaluate TorGNN using the benchmark protocol from [CF-ARX-M06-A1], enforcing the same parameter budget, train/validation/test splits, and reporting conventions as baseline GNNs. Include explicit accounting for torsion preprocessing and message-passing overhead.",
      "measurements": [
        "Task performance on benchmark datasets",
        "Parameter count",
  

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-046 — HF-E04 (HypothesisFork, easy)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in federated learning explores retrieval-augmented fine-tuning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{"hypotheses": ["H1: retrieval-augmented fine-tuning improves primary metric in federated learning", "H2: gains are due to optimization rather than architecture", "H3: effect disappears under distribution shift"], "validation_steps": ["controlled ablation on core module", "matched baseline under same data split", "statistical significance check on primary metric"], "rationale": "Each hypothesis isolates a distinct mechanism and can be falsified.", "branches": [{"id": "b1", "content": "architecture-centric explanation"}, {"id": "b2", "content": "data-centric explanation"}]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-047 — EM-ARX-H07 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-H07-A1] (arXiv:2412.15246v1) Accelerating Retrieval-Augmented Generation. An evolving solution to address hallucination and enhance accuracy in large language models (LLMs) is Retrieval-Augmented Generation (RAG), which involves augmenting LLMs with information retrieved from an external knowledge source, such as the web. This paper profiles several RAG execution pipelines and demystifies the complex interplay between their retrieval and generation phases. We demonstrate that while exact retrieval schemes are expensive, they can reduce inference time compared to approximate retrieval variants because an exact retrieval model can send a smaller but more accurate list of documents to the generative model while maintaining the same end-to-end accuracy. This observation motivates the acceleration of the exact nearest neighbor search for RAG. In this work, we design Intelligent Knowledge Store (IKS), a type-2 CXL device that implements a scale-out near-memory accel
- [EM-ARX-H07-A2] (arXiv:2504.01883v1) CoRAG: Collaborative Retrieval-Augmented Generation. Retrieval-Augmented Generation (RAG) models excel in knowledge-intensive tasks, especially under few-shot learning constraints. We introduce CoRAG, a framework extending RAG to collaborative settings, where clients jointly train a shared model using a collaborative passage store. To evaluate CoRAG, we introduce CRAB, a benchmark for collaborative homogeneous open-domain question answering. Our experiments demonstrate that CoRAG consistently outperforms both parametric collaborative learning methods and locally trained RAG models in low-resource scenarios. Further analysis reveals the critical importance of relevant passages within the shared store, the surprising benefits of incorporating irrelevant passages, and the potential for hard negatives to negatively impact performance. This introduces a novel consideration in collaborative RAG: the trade-off between leveraging a collectively en
- [EM-ARX-H07-A3] (arXiv:2309.09836v2) RECAP: Retrieval-Augmented Audio Captioning. We present RECAP (REtrieval-Augmented Audio CAPtioning), a novel and effective audio captioning system that generates captions conditioned on an input audio and other captions similar to the audio retrieved from a datastore. Additionally, our proposed method can transfer to any domain without the need for any additional fine-tuning. To generate a caption for an audio sample, we leverage an audio-text model CLAP to retrieve captions similar to it from a replaceable datastore, which are then used to construct a prompt. Next, we feed this prompt to a GPT-2 decoder and introduce cross-attention layers between the CLAP encoder and GPT-2 to condition the audio for caption generation. Experiments on two benchmark datasets, Clotho and AudioCaps, show that RECAP achieves competitive performance in in-domain settings and significant improvements in out-of-domain settings. Additionally, due to its 
- [EM-ARX-H07-A4] (arXiv:2503.03434v1) RASD: Retrieval-Augmented Speculative Decoding. Speculative decoding accelerates inference in large language models (LLMs) by generating draft tokens for target model verification. Current approaches for obtaining draft tokens rely on lightweight draft models or additional model structures to generate draft tokens and retrieve context from databases. Due to the draft model's small size and limited training data, model-based speculative decoding frequently becomes less effective in out-of-domain scenarios. Additionally, the time cost of the drafting phase results in a low upper limit on acceptance length during the verification step, limiting overall efficiency. This paper proposes RASD (Retrieval-Augmented Speculative Decoding), which adopts retrieval methods to enhance model-based speculative decoding. We introduce tree pruning and tree fusion to achieve this. Specifically, we develop a pruning method based on the draft model's proba

### Model output

```json
{
  "conclusion": "Across the provided abstracts, retrieval augmentation appears to be a broadly useful design pattern for improving generation quality, domain transfer, collaboration, and inference efficiency, but its benefits depend strongly on retrieval quality, datastore composition, and system-level execution costs. The strongest shared conclusion is that retrieval is not merely an accuracy add-on: it can reshape the efficiency-quality trade-off in RAG pipelines, collaborative QA, audio captioning, and speculative decoding [EM-ARX-H07-A1][EM-ARX-H07-A2][EM-ARX-H07-A3][EM-ARX-H07-A4].",
  "supporting_evidence": [
    {
      "id": "EM-ARX-H07-A1",
      "evidence": "Exact retrieval in RAG can be expensive, but the abstract reports that it may reduce end-to-end inference time compared with approximate retrieval because it sends a smaller, more accurate document list to the generator while maintaining accuracy. This supports the conclusion that retrieval design affects both quality and efficiency."
    },
    {
      "id": "EM-ARX-H07-A2",
      "evidence": "CoRAG extends RAG to collaborative settings and is reported to outperform parametric collaborative learning and locally trained RAG in low-resource open-domain QA. This supports the claim that shared retrieval resources can improve performance in collaborative, data-scarce settings."
    },
    {
      "id": "EM-ARX-H07-A3",
      "evidence": "RECAP retrieves similar captions from a datastore for audio captioning and achieves competitive in-domain performance plus significant out-of-domain improvements without additional fine-tuning. This supports the conclusion that retrieval augmentation can improve domain transfer beyond text-only QA."
    },
    {
      "id": "EM-ARX-H07-A4",
      "evidence": "RASD uses retrieval to improve speculative decoding, motivated by small draft models becoming less effective out of domain and by drafting-phase time costs. This supports the conclusion that retrieval can also serve inference acceleration, not only knowledge injection."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-ARX-H07-A1",
      "evidence": "The abstract notes that exact retrieval schemes are expensive, indicating that retrieval augmentation can introduce substantial system costs even when it improves the end-to-end trade-off."
    },
    {
      "id": "EM-ARX-H07-A2",
      "evidence": "CoRAG analysis finds that relevant passages are critically important, irrelevant passages can have surprising benefits, and hard negatives may negatively impact performance. This complicates any blanket conclusion that adding more retrieved or shared passages is always beneficial."
    },
    {
      "id": "EM-ARX-H07-A4",
      "evidence": "The abstract frames RASD as addressing limitations of existing model-based speculative decoding, including out-of-domain weakness and drafting-phase time cost, but does not provide quantitative results in the provided text. The strength of evidence for efficiency gains is therefore uncertain from the abstract alone."
    }
  ],
  "open_questions": [
    "How large are the measured accuracy, latency, and cost gains across comparable workloads? The abstracts provide directional claims, but only limited quantitative detail is available here [EM-ARX-H07-A1][EM-ARX-H07-A2][EM-ARX-H07-A3][EM-ARX-H07-A4].",
    "When does exact retrieval outperform approximate retrieval after accounting for hardware cost, datastore scale, update frequency, and deployment constraints? The provided evidence establishes the possibility but not the full operating envelope [EM-ARX-H07-A1].",
    "Why can irrelevant passages sometimes help in collaborative RAG, and under what conditions do hard negatives harm performance? The abstract flags these effects but does not fully explain their mechanisms [EM-ARX-H07-A2].",
    "How well do retrieval-augmented methods transfer across modalities and tasks beyond the reported audio captioning, open-domain QA, RAG inference, and 

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-048 — CF-ARX-M08 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M08-A1] (arXiv:2309.09836v2) Main claim conflicts with peer studies. RECAP: Retrieval-Augmented Audio Captioning. We present RECAP (REtrieval-Augmented Audio CAPtioning), a novel and effective audio captioning system that generates captions conditioned on an input audio and other captions similar to the audio retrieved from a datastore. Additionally, our proposed method can transfer to any domain without the need for any additional fine-tuning. To generate a caption for an audio sample, we leverage an audio-text model CLAP to retrieve captions similar to it from a replaceable datastore, which are then used to construct a prompt. Next, we feed this prompt to a GPT-2 decoder and introduce cross-attention layers between the CLAP encoder and GPT-2 to condition the audio for caption generation. Experiments on two benchmark datasets, Clotho and AudioCaps, show that RECAP achieves competitive performance in in-domain settings and significant improvements in out-of-domain settings. Additionally, due to its 
- [CF-ARX-M08-A2] (arXiv:2503.03434v1) Main claim conflicts with peer studies. RASD: Retrieval-Augmented Speculative Decoding. Speculative decoding accelerates inference in large language models (LLMs) by generating draft tokens for target model verification. Current approaches for obtaining draft tokens rely on lightweight draft models or additional model structures to generate draft tokens and retrieve context from databases. Due to the draft model's small size and limited training data, model-based speculative decoding frequently becomes less effective in out-of-domain scenarios. Additionally, the time cost of the drafting phase results in a low upper limit on acceptance length during the verification step, limiting overall efficiency. This paper proposes RASD (Retrieval-Augmented Speculative Decoding), which adopts retrieval methods to enhance model-based speculative decoding. We introduce tree pruning and tree fusion to achieve this. Specifically, we develop a pruning method based on the draft model's proba
- [CF-ARX-M08-A3] (arXiv:2404.13892v2) Retrieval-Augmented Audio Deepfake Detection. With recent advances in speech synthesis including text-to-speech (TTS) and voice conversion (VC) systems enabling the generation of ultra-realistic audio deepfakes, there is growing concern about their potential misuse. However, most deepfake (DF) detection methods rely solely on the fuzzy knowledge learned by a single model, resulting in performance bottlenecks and transparency issues. Inspired by retrieval-augmented generation (RAG), we propose a retrieval-augmented detection (RAD) framework that augments test samples with similar retrieved samples for enhanced detection. We also extend the multi-fusion attentive classifier to integrate it with our proposed RAD framework. Extensive experiments show the superior performance of the proposed RAD framework over baseline methods, achieving state-of-the-art results on the ASVspoof 2021 DF set and competitive results on the 2019 and 2021 LA 

### Model output

```json
{"contradictions":[{"id":"C1","description":"Apparent conflict about out-of-domain robustness: RECAP claims its retrieval-augmented audio captioning method can transfer to any domain without additional fine-tuning and reports significant out-of-domain improvements, while RASD says existing model-based speculative decoding is frequently less effective out-of-domain because small draft models and limited training data weaken draft generation.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A2"],"status":"apparent contradiction, not a direct empirical contradiction, because RECAP studies audio caption generation while RASD studies LLM speculative decoding."},{"id":"C2","description":"Different strength of retrieval-augmentation claims: RECAP presents retrieval augmentation as enabling broad domain transfer for audio captioning, RAD reports retrieval-augmented detection as superior on ASVspoof 2021 DF and competitive on ASVspoof 2019/2021 LA, and RASD frames retrieval as a way to improve speculative decoding rather than as unconditional domain transfer.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A2","CF-ARX-M08-A3"],"status":"scope contradiction: one abstract uses a broad transfer claim, while the others make task-specific or conditional claims."},{"id":"C3","description":"Potential methodological tension in what retrieval is claimed to solve: RECAP retrieves captions using CLAP and feeds them as prompt context to a GPT-2 decoder with audio conditioning, while RAD retrieves similar samples to improve deepfake detection and transparency. Both report benefits from retrieval, but their retrieved objects, outputs, and evaluation goals differ, so evidence from one cannot directly validate the other.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A3"],"status":"methodological mismatch rather than a proven contradiction."}],"causes":[{"id":"CAUSE1","description":"Task mismatch likely explains much of the apparent conflict: RECAP addresses audio captioning, RASD addresses speculative decoding for LLM inference, and RAD addresses audio deepfake detection.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A2","CF-ARX-M08-A3"],"uncertainty":"The abstracts do not report shared datasets, metrics, or common experimental settings, so cross-paper comparability is uncertain."},{"id":"CAUSE2","description":"The systems retrieve different kinds of information: RECAP retrieves captions from a replaceable datastore using CLAP, RASD uses retrieval methods along with tree pruning and tree fusion for speculative decoding, and RAD retrieves similar samples for detection.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A2","CF-ARX-M08-A3"],"uncertainty":"The abstracts do not provide enough detail to identify which retrieval component or datastore property is responsible for the reported gains."},{"id":"CAUSE3","description":"Different bottlenecks and baselines may drive the difference: RASD focuses on weaknesses of small draft models and limited training data in out-of-domain speculative decoding, RECAP evaluates captioning on Clotho and AudioCaps, and RAD evaluates detection on ASVspoof 2021 DF plus ASVspoof 2019/2021 LA.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A2","CF-ARX-M08-A3"],"uncertainty":"The abstracts do not include exact baseline configurations, metric definitions, or effect sizes."},{"id":"CAUSE4","description":"Claim breadth differs: RECAP says it can transfer to any domain without additional fine-tuning, while RAD limits its claim to state-of-the-art or competitive results on named ASVspoof sets, and RASD describes retrieval augmentation as an efficiency improvement for speculative decoding.","evidence":["CF-ARX-M08-A1","CF-ARX-M08-A2","CF-ARX-M08-A3"],"uncertainty":"RECAP's abstract is truncated after 'due to its', so missing qualifications may narrow the broad 'any domain' wording."}],"reconciliation_experiments":[{"id":"EXP1","description":"Run a controlled out-of-domain retrieval-ablation study for RECAP-style audio captioning: compare retrieval enabled, retrieval dis

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-049 — HF-M01 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in causal inference in healthcare explores curriculum learning, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_overlap_support",
      "claim": "Curriculum learning improves causal effect estimation through a causal-data mechanism: training first on patients with stronger covariate overlap or less extreme propensities helps the model learn less biased representations before introducing harder low-overlap cases. This is a proposed hypothesis from the prompt context; no abstracts were provided, so no empirical claim can be grounded with [ID] tags.",
      "distinguishing_prediction": "Benefits should be largest in high-confounding or low-overlap regimes, should improve representation balance and subgroup effect estimates, and should depend on the curriculum being ordered by overlap-related difficulty."
    },
    {
      "id": "H2_optimization_stability",
      "claim": "Curriculum learning improves results mainly through optimization effects rather than causal structure: easier early examples reduce gradient variance, instability, or poor early minima. This is a proposed hypothesis from the prompt context; no abstracts were provided, so no empirical claim can be grounded with [ID] tags.",
      "distinguishing_prediction": "Curriculum gains should be reproducible by non-causal optimization controls such as warm starts, learning-rate schedules, gradient clipping, easier loss schedules, or balanced mini-batch construction, even when curriculum ordering is not based on causal overlap."
    },
    {
      "id": "H3_evaluation_protocol_artifact",
      "claim": "Reported gains are not a stable property of curriculum learning but arise from evaluation protocol choices such as dataset splits, weak baselines, unequal hyperparameter budgets, early stopping, or compute mismatch. This is a proposed hypothesis from the prompt context; no abstracts were provided, so no empirical claim can be grounded with [ID] tags.",
      "distinguishing_prediction": "The apparent advantage should shrink or disappear under repeated splits, matched compute, equal tuning budgets, stronger baselines, and preregistered metrics."
    }
  ],
  "validation_steps": [
    {
      "step": "Build controlled curriculum variants",
      "details": "Compare overlap-based curricula, outcome-loss-based curricula, random ordering, reversed ordering, and anti-curricula. Keep architecture, total updates, batch size, early stopping policy, and hyperparameter search budget fixed."
    },
    {
      "step": "Create mechanism-sensitive regimes",
      "details": "Run experiments on datasets or simulations with controlled confounding strength, treatment imbalance, overlap violation, outcome noise, and treatment-effect heterogeneity. H1 is supported only if overlap-based curricula help specifically when overlap and confounding make causal estimation difficult."
    },
    {
      "step": "Instrument optimization dynamics",
      "details": "Track gradient variance, gradient norm spikes, loss curvature proxies, convergence speed, validation loss, and stability across seeds. H2 is supported if these traces explain the gains and optimization-matched baselines recover similar performance."
    },
    {
      "step": "Measure causal-specific outcomes",
      "details": "Evaluate PEHE where ground truth is available, ATE error, policy value, treatment-effect calibration, representation balance, propensity calibration, and subgroup errors across overlap strata. H1 requires improvements on causal metrics beyond ordinary predictive loss."
    },
    {
      "step": "Use strict protocol controls",
      "details": "Repeat across many seeds and splits; use identical compute budgets; tune baselines and curricula with the same search space; report confidence intervals; avoid selecting checkpoints by test-set causal metrics. H3 is supported if gains vanish under these controls."
    },
    {
      "step": "Run ablations that separate ordering from weighting",
      "details": "Compare curriculum ordering against equivalent static sample weighting and

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-050 — EM-ARX-E09 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-E09-A1] (arXiv:2404.13892v2) Retrieval-Augmented Audio Deepfake Detection. With recent advances in speech synthesis including text-to-speech (TTS) and voice conversion (VC) systems enabling the generation of ultra-realistic audio deepfakes, there is growing concern about their potential misuse. However, most deepfake (DF) detection methods rely solely on the fuzzy knowledge learned by a single model, resulting in performance bottlenecks and transparency issues. Inspired by retrieval-augmented generation (RAG), we propose a retrieval-augmented detection (RAD) framework that augments test samples with similar retrieved samples for enhanced detection. We also extend the multi-fusion attentive classifier to integrate it with our proposed RAD framework. Extensive experiments show the superior performance of the proposed RAD framework over baseline methods, achieving state-of-the-art results on the ASVspoof 2021 DF set and competitive results on the 2019 and 2021 LA 
- [EM-ARX-E09-A2] (arXiv:2602.14374v1) Differentially Private Retrieval-Augmented Generation. Retrieval-augmented generation (RAG) is a widely used framework for reducing hallucinations in large language models (LLMs) on domain-specific tasks by retrieving relevant documents from a database to support accurate responses. However, when the database contains sensitive corpora, such as medical records or legal documents, RAG poses serious privacy risks by potentially exposing private information through its outputs. Prior work has demonstrated that one can practically craft adversarial prompts that force an LLM to regurgitate the augmented contexts. A promising direction is to integrate differential privacy (DP), a privacy notion that offers strong formal guarantees, into RAG systems. However, naively applying DP mechanisms into existing systems often leads to significant utility degradation. Particularly for RAG systems, DP can reduce the usefulness of the augmented contexts leadin

### Model output

```json
{
  "conclusion": "Retrieval augmentation appears to be a promising strategy for improving model performance and transparency in tasks where external examples or documents can provide useful context, including audio deepfake detection and domain-specific generation. The strongest direct evidence here is for audio deepfake detection: retrieval-augmented detection improves over baseline detectors and reaches state-of-the-art or competitive ASVspoof results [EM-ARX-E09-A1]. However, retrieval augmentation is not automatically safe to deploy in sensitive settings because retrieved private context can be exposed through model outputs, including under adversarial prompting [EM-ARX-E09-A2]. A balanced research conclusion is that retrieval augmentation can improve accuracy-oriented outcomes, but privacy-preserving deployment remains an unresolved design problem with possible utility tradeoffs [EM-ARX-E09-A2].",
  "supporting_evidence": [
    {
      "id": "EM-ARX-E09-A1",
      "evidence": "The RAD framework augments audio deepfake test samples with similar retrieved samples and reports superior performance over baseline methods, including state-of-the-art results on ASVspoof 2021 DF and competitive results on ASVspoof 2019 and 2021 LA."
    },
    {
      "id": "EM-ARX-E09-A1",
      "evidence": "The abstract states that detectors relying only on the fuzzy knowledge of a single model face performance bottlenecks and transparency issues, motivating retrieval-augmented detection."
    },
    {
      "id": "EM-ARX-E09-A2",
      "evidence": "The abstract describes RAG as a widely used framework for reducing hallucinations on domain-specific tasks by retrieving relevant documents to support accurate responses."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-ARX-E09-A2",
      "evidence": "RAG can create serious privacy risks when databases contain sensitive corpora, because outputs may expose private information and adversarial prompts can force regurgitation of augmented contexts."
    },
    {
      "id": "EM-ARX-E09-A2",
      "evidence": "Although differential privacy is proposed as a promising mitigation, naive DP mechanisms can significantly degrade utility by reducing the usefulness of augmented contexts."
    }
  ],
  "open_questions": [
    "How much of RAD's reported performance gain in audio deepfake detection generalizes beyond the cited ASVspoof settings is uncertain from the abstract alone [EM-ARX-E09-A1].",
    "Whether retrieval augmentation improves transparency in practice, rather than only addressing a stated transparency limitation of single-model detectors, is not fully established by the provided abstract [EM-ARX-E09-A1].",
    "What privacy-preserving retrieval design best balances formal differential privacy guarantees with useful retrieved context remains open, since naive DP may degrade utility [EM-ARX-E09-A2].",
    "The abstracts address different application areas, audio deepfake detection and language-model RAG, so conclusions about retrieval augmentation as a general paradigm should be treated as suggestive rather than definitive [EM-ARX-E09-A1, EM-ARX-E09-A2]."
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-051 — CF-ARX-M10 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M10-A1] (arXiv:2302.04304v3) Main claim conflicts with peer studies. Q-Diffusion: Quantizing Diffusion Models. Diffusion models have achieved great success in image synthesis through iterative noise estimation using deep neural networks. However, the slow inference, high memory consumption, and computation intensity of the noise estimation model hinder the efficient adoption of diffusion models. Although post-training quantization (PTQ) is considered a go-to compression method for other tasks, it does not work out-of-the-box on diffusion models. We propose a novel PTQ method specifically tailored towards the unique multi-timestep pipeline and model architecture of the diffusion models, which compresses the noise estimation network to accelerate the generation process. We identify the key difficulty of diffusion model quantization as the changing output distributions of noise estimation networks over multiple time steps and the bimodal activation distribution of the shortcut layers within the nois
- [CF-ARX-M10-A2] (arXiv:2312.08825v1) Main claim conflicts with peer studies. Guided Diffusion from Self-Supervised Diffusion Features. Guidance serves as a key concept in diffusion models, yet its effectiveness is often limited by the need for extra data annotation or classifier pretraining. That is why guidance was harnessed from self-supervised learning backbones, like DINO. However, recent studies have revealed that the feature representation derived from diffusion model itself is discriminative for numerous downstream tasks as well, which prompts us to propose a framework to extract guidance from, and specifically for, diffusion models. Our research has yielded several significant contributions. Firstly, the guidance signals from diffusion models are on par with those from class-conditioned diffusion models. Secondly, feature regularization, when based on the Sinkhorn-Knopp algorithm, can further enhance feature discriminability in comparison to unconditional diffusion models. Thirdly, we have constructed an online 
- [CF-ARX-M10-A3] (arXiv:2311.17516v4) MMA-Diffusion: MultiModal Attack on Diffusion Models. In recent years, Text-to-Image (T2I) models have seen remarkable advancements, gaining widespread adoption. However, this progress has inadvertently opened avenues for potential misuse, particularly in generating inappropriate or Not-Safe-For-Work (NSFW) content. Our work introduces MMA-Diffusion, a framework that presents a significant and realistic threat to the security of T2I models by effectively circumventing current defensive measures in both open-source models and commercial online services. Unlike previous approaches, MMA-Diffusion leverages both textual and visual modalities to bypass safeguards like prompt filters and post-hoc safety checkers, thus exposing and highlighting the vulnerabilities in existing defense mechanisms.

### Model output

```json
{
  "contradictions": [
    {
      "id": "C1",
      "description": "No direct contradiction can be verified between the quantization claim in [CF-ARX-M10-A1] and the guidance claim in [CF-ARX-M10-A2]. [CF-ARX-M10-A1] states that post-training quantization does not work out-of-the-box for diffusion models because diffusion inference has multi-timestep distribution shifts and bimodal shortcut-layer activations. [CF-ARX-M10-A2] instead concerns extracting guidance from diffusion-model features and claims those guidance signals are on par with class-conditioned diffusion models. These claims address different mechanisms and metrics.",
      "evidence": [
        "CF-ARX-M10-A1",
        "CF-ARX-M10-A2"
      ],
      "uncertainty": "The metadata says the main claims conflict with peer studies, but no peer-study abstracts are provided. With only these abstracts, this is an apparent cross-topic mismatch rather than a confirmed contradiction."
    },
    {
      "id": "C2",
      "description": "No direct contradiction can be verified between the quantization claim in [CF-ARX-M10-A1] and the safety-attack claim in [CF-ARX-M10-A3]. [CF-ARX-M10-A1] focuses on compressing diffusion noise-estimation networks for faster generation and identifies timestep-varying output distributions and bimodal shortcut-layer activations as quantization challenges. [CF-ARX-M10-A3] focuses on multimodal attacks that bypass prompt filters and post-hoc safety checkers in text-to-image systems. Compression difficulty and safety-filter bypass can both be true.",
      "evidence": [
        "CF-ARX-M10-A1",
        "CF-ARX-M10-A3"
      ],
      "uncertainty": "The abstracts do not report whether quantized models were evaluated for safety or whether safety attacks were tested on quantized diffusion models."
    },
    {
      "id": "C3",
      "description": "No direct contradiction can be verified between the guidance claim in [CF-ARX-M10-A2] and the safety-attack claim in [CF-ARX-M10-A3]. [CF-ARX-M10-A2] claims diffusion-derived features can provide guidance comparable to class-conditioned diffusion guidance and that Sinkhorn-Knopp regularization can improve feature discriminability. [CF-ARX-M10-A3] claims multimodal textual and visual attacks can bypass safeguards such as prompt filters and post-hoc safety checkers. Improved guidance or feature discriminability does not, by itself, imply improved safety filtering.",
      "evidence": [
        "CF-ARX-M10-A2",
        "CF-ARX-M10-A3"
      ],
      "uncertainty": "The abstracts do not state whether the guidance method in [CF-ARX-M10-A2] was evaluated under adversarial multimodal safety attacks like those in [CF-ARX-M10-A3]."
    },
    {
      "id": "C4",
      "description": "The strongest verified contradiction is not among the three supplied abstracts themselves, but between each abstract's reported main claim and unspecified peer studies. [CF-ARX-M10-A1] is marked as conflicting with peer studies and claims generic PTQ does not work out-of-the-box for diffusion models. [CF-ARX-M10-A2] is also marked as conflicting with peer studies and claims diffusion-internal features can provide guidance on par with class-conditioned diffusion models. However, the peer-study claims are absent, so the opposing propositions cannot be cited directly.",
      "evidence": [
        "CF-ARX-M10-A1",
        "CF-ARX-M10-A2"
      ],
      "uncertainty": "Because the peer studies are not provided, the contradiction can only be identified as metadata-level conflict, not as a fully grounded abstract-to-abstract disagreement."
    }
  ],
  "causes": [
    {
      "id": "CA1",
      "description": "Different research axes likely create apparent conflict: [CF-ARX-M10-A1] studies efficiency and quantization, [CF-ARX-M10-A2] studies guidance and diffusion-feature discriminability, and [CF-ARX-M10-A3] studies adversarial safety bypasses. Claims from one axis may not transfer to the others.",
      "evidence": [
        "CF-ARX-M10-

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-052 — HF-M02 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in causal inference in healthcare explores Bayesian optimization, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1_mechanism_effect",
      "statement": "Bayesian optimization improves causal inference performance because it selects configurations that better support causal mechanisms, such as improved balance, overlap, effective sample size, calibration of treatment effects, or robustness to confounding. Uncertainty: no abstracts or citation IDs were provided, so this is an uncited, falsifiable hypothesis rather than a claim grounded in evidence."
    },
    {
      "id": "H2_optimization_effect",
      "statement": "Bayesian optimization improves reported performance mainly through more efficient hyperparameter search and compute allocation, independent of causal mechanism-specific improvements. Uncertainty: no abstracts or citation IDs were provided, so this is an uncited, falsifiable hypothesis rather than a claim grounded in evidence."
    },
    {
      "id": "H3_protocol_artifact",
      "statement": "Reported gains are driven by evaluation protocol choices, dataset properties, or weak baselines rather than a stable advantage of Bayesian optimization. Uncertainty: no abstracts or citation IDs were provided, so this is an uncited, falsifiable hypothesis rather than a claim grounded in evidence."
    }
  ],
  "validation_steps": [
    {
      "hypothesis_id": "H1_mechanism_effect",
      "steps": [
        "Run Bayesian optimization, random search, grid search, and expert defaults under matched trial counts, wall-clock limits, seeds, and search spaces.",
        "Measure causal diagnostics alongside final performance: standardized mean differences, propensity overlap, effective sample size, treatment-effect calibration, subgroup error, and sensitivity to unobserved confounding.",
        "Test mediation: estimate whether improvements in balance or overlap explain improvements in treatment-effect error.",
        "Falsification criterion: reject H1 if Bayesian optimization improves final outcome metrics without improving mechanism-facing diagnostics, or if diagnostic improvements do not predict treatment-effect performance."
      ]
    },
    {
      "hypothesis_id": "H2_optimization_effect",
      "steps": [
        "Compare Bayesian optimization with random search, Hyperband or ASHA, grid search, and expert defaults using identical model classes, preprocessing, validation objectives, search spaces, and compute budgets.",
        "Plot best-so-far validation and test curves against number of trials, GPU hours, and wall-clock time.",
        "Repeat with search spaces narrowed around expert defaults and widened to include low-quality regions.",
        "Falsification criterion: reject H2 if Bayesian optimization remains superior after matching compute, trial count, early stopping rules, and search-space design while also showing causal-diagnostic improvements that explain the gain."
      ]
    },
    {
      "hypothesis_id": "H3_protocol_artifact",
      "steps": [
        "Pre-register a factorial benchmark varying dataset, treatment prevalence, confounding strength, outcome noise, sample size, split strategy, baseline strength, and target metric.",
        "Include synthetic or semi-synthetic datasets where ground-truth treatment effects are known, plus real healthcare datasets where only proxy or policy-relevant metrics are available.",
        "Run all methods with repeated seeds and report confidence intervals, not only best runs.",
        "Perform leave-one-dataset-out and leave-one-protocol-out analyses to test whether gains generalize.",
        "Falsification criterion: reject H3 if Bayesian optimization shows consistent gains across datasets, protocols, and strong baselines, with low sensitivity to split strategy and metric choice."
      ]
    }
  ],
  "rationale": {
    "design_principle": "The hypotheses are mutually testable because H1 predicts improvement through causal diagnostics, H2 predicts improvement through search efficiency without requiring causal-diagnostic changes, 

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-053 — EM-ARX-H11 (EvidenceMerge, hard)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-H11-A1] (arXiv:2311.17516v4) MMA-Diffusion: MultiModal Attack on Diffusion Models. In recent years, Text-to-Image (T2I) models have seen remarkable advancements, gaining widespread adoption. However, this progress has inadvertently opened avenues for potential misuse, particularly in generating inappropriate or Not-Safe-For-Work (NSFW) content. Our work introduces MMA-Diffusion, a framework that presents a significant and realistic threat to the security of T2I models by effectively circumventing current defensive measures in both open-source models and commercial online services. Unlike previous approaches, MMA-Diffusion leverages both textual and visual modalities to bypass safeguards like prompt filters and post-hoc safety checkers, thus exposing and highlighting the vulnerabilities in existing defense mechanisms.
- [EM-ARX-H11-A2] (arXiv:2405.04717v1) Remote Diffusion. I explored adapting Stable Diffusion v1.5 for generating domain-specific satellite and aerial images in remote sensing. Recognizing the limitations of existing models like Midjourney and Stable Diffusion, trained primarily on natural RGB images and lacking context for remote sensing, I used the RSICD dataset to train a Stable Diffusion model with a loss of 0.2. I incorporated descriptive captions from the dataset for text-conditioning. Additionally, I created a synthetic dataset for a Land Use Land Classification (LULC) task, employing prompting techniques with RAG and ChatGPT and fine-tuning a specialized remote sensing LLM. However, I faced challenges with prompt quality and model performance. I trained a classification model (ResNet18) on the synthetic dataset achieving 49.48% test accuracy in TorchGeo to create a baseline. Quantitative evaluation through FID scores and qualitative fe
- [EM-ARX-H11-A3] (arXiv:2311.15435v1) Functional Diffusion. We propose a new class of generative diffusion models, called functional diffusion. In contrast to previous work, functional diffusion works on samples that are represented by functions with a continuous domain. Functional diffusion can be seen as an extension of classical diffusion models to an infinite-dimensional domain. Functional diffusion is very versatile as images, videos, audio, 3D shapes, deformations, \etc, can be handled by the same framework with minimal changes. In addition, functional diffusion is especially suited for irregular data or data defined in non-standard domains. In our work, we derive the necessary foundations for functional diffusion and propose a first implementation based on the transformer architecture. We show generative results on complicated signed distance functions and deformation functions defined on 3D surfaces.
- [EM-ARX-H11-A4] (arXiv:2404.01579v1) Diffusion Deepfake. Recent progress in generative AI, primarily through diffusion models, presents significant challenges for real-world deepfake detection. The increased realism in image details, diverse content, and widespread accessibility to the general public complicates the identification of these sophisticated deepfakes. Acknowledging the urgency to address the vulnerability of current deepfake detectors to this evolving threat, our paper introduces two extensive deepfake datasets generated by state-of-the-art diffusion models as other datasets are less diverse and low in quality. Our extensive experiments also showed that our dataset is more challenging compared to the other face deepfake datasets. Our strategic dataset creation not only challenge the deepfake detectors but also sets a new benchmark for more evaluation. Our comprehensive evaluation reveals the struggle of existing detection methods,

### Model output

```json
{
  "conclusion": "The abstracts collectively suggest that diffusion models are rapidly expanding in capability and application scope, from multimodal text-to-image systems to remote sensing and continuous-domain functional data, but their safety, reliability, and evaluation infrastructure are not keeping pace. Evidence indicates both methodological breadth and domain-specific promise, while also showing concrete vulnerabilities in safeguards, difficulty detecting diffusion-generated deepfakes, and unresolved performance/data-quality issues in specialized applications.",
  "supporting_evidence": [
    {
      "id": "EM-ARX-H11-A3",
      "evidence": "Functional Diffusion extends diffusion modeling to function-valued samples over continuous domains and reports that images, videos, audio, 3D shapes, deformations, irregular data, and non-standard domains can be handled in a shared framework with minimal changes. This supports the conclusion that diffusion methods are broadening methodologically and becoming applicable beyond standard image generation."
    },
    {
      "id": "EM-ARX-H11-A2",
      "evidence": "Remote Diffusion adapts Stable Diffusion v1.5 to satellite and aerial imagery using RSICD captions and synthetic LULC data, supporting the conclusion that diffusion models have domain-specific potential outside natural RGB imagery."
    },
    {
      "id": "EM-ARX-H11-A1",
      "evidence": "MMA-Diffusion demonstrates that current text-to-image safeguards can be bypassed through multimodal textual and visual attacks against both open-source models and commercial services, exposing weaknesses in prompt filters and post-hoc safety checkers. This supports the conclusion that safety mechanisms lag behind misuse capabilities."
    },
    {
      "id": "EM-ARX-H11-A4",
      "evidence": "Diffusion Deepfake reports that diffusion-generated deepfakes are increasingly realistic, diverse, and accessible, and that existing detection methods struggle on newly introduced challenging datasets. This supports the conclusion that evaluation and detection infrastructure remains insufficient for emerging diffusion outputs."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-ARX-H11-A2",
      "evidence": "Remote Diffusion reports challenges with prompt quality and model performance, and its synthetic-data ResNet18 baseline achieves 49.48% test accuracy. This tempers claims of mature domain-specific deployment and indicates that adaptation to specialized domains remains difficult."
    },
    {
      "id": "EM-ARX-H11-A3",
      "evidence": "Functional Diffusion presents foundations and a first transformer-based implementation with generative results on signed distance functions and deformation functions, but the abstract does not establish broad empirical superiority across all listed modalities. This limits certainty about practical generality."
    }
  ],
  "open_questions": [
    {
      "question": "Can diffusion safeguards be made robust against multimodal attacks that combine textual and visual inputs?",
      "grounding": "MMA-Diffusion shows such attacks can bypass prompt filters and post-hoc safety checkers in open-source and commercial systems, but the abstract does not provide a resolved defense strategy [EM-ARX-H11-A1]."
    },
    {
      "question": "How well do diffusion deepfake detectors generalize to newer, more diverse diffusion-generated datasets?",
      "grounding": "Diffusion Deepfake reports that existing detection methods struggle on its new challenging datasets, leaving detector robustness and benchmark coverage unresolved [EM-ARX-H11-A4]."
    },
    {
      "question": "What data, prompting, and evaluation methods are needed for reliable domain-specific diffusion in remote sensing?",
      "grounding": "Remote Diffusion reports prompt-quality and model-performance challenges, as well as a modest 49.48% ResNet18 baseline on synthetic LULC data [EM-ARX-H11-A2]."
    },
    {
      "question": "Will function

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-054 — CF-ARX-M12 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M12-A1] (arXiv:2311.15435v1) Main claim conflicts with peer studies. Functional Diffusion. We propose a new class of generative diffusion models, called functional diffusion. In contrast to previous work, functional diffusion works on samples that are represented by functions with a continuous domain. Functional diffusion can be seen as an extension of classical diffusion models to an infinite-dimensional domain. Functional diffusion is very versatile as images, videos, audio, 3D shapes, deformations, \etc, can be handled by the same framework with minimal changes. In addition, functional diffusion is especially suited for irregular data or data defined in non-standard domains. In our work, we derive the necessary foundations for functional diffusion and propose a first implementation based on the transformer architecture. We show generative results on complicated signed distance functions and deformation functions defined on 3D surfaces.
- [CF-ARX-M12-A2] (arXiv:2404.01579v1) Main claim conflicts with peer studies. Diffusion Deepfake. Recent progress in generative AI, primarily through diffusion models, presents significant challenges for real-world deepfake detection. The increased realism in image details, diverse content, and widespread accessibility to the general public complicates the identification of these sophisticated deepfakes. Acknowledging the urgency to address the vulnerability of current deepfake detectors to this evolving threat, our paper introduces two extensive deepfake datasets generated by state-of-the-art diffusion models as other datasets are less diverse and low in quality. Our extensive experiments also showed that our dataset is more challenging compared to the other face deepfake datasets. Our strategic dataset creation not only challenge the deepfake detectors but also sets a new benchmark for more evaluation. Our comprehensive evaluation reveals the struggle of existing detection methods,
- [CF-ARX-M12-A3] (arXiv:2307.05782v2) Large Language Models. Artificial intelligence is making spectacular progress, and one of the best examples is the development of large language models (LLMs) such as OpenAI's GPT series. In these lectures, written for readers with a background in mathematics or physics, we give a brief history and survey of the state of the art, and describe the underlying transformer architecture in detail. We then explore some current ideas on how LLMs work and how models trained to predict the next word in a text are able to perform other tasks displaying intelligence.

### Model output

```json
{
  "contradictions": [
    {
      "id": "C1",
      "claim_a": "Functional diffusion is framed as a broadly versatile generative framework for continuous-domain function representations, with claimed applicability to images, videos, audio, 3D shapes, deformations, irregular data, and non-standard domains with minimal changes [CF-ARX-M12-A1].",
      "claim_b": "Diffusion models are framed as a source of increasingly realistic, diverse, and accessible deepfakes that make real-world detection significantly harder, with existing detectors struggling on newly introduced diffusion-generated deepfake datasets [CF-ARX-M12-A2].",
      "contradiction_type": "apparent application-level tension",
      "why_it_conflicts": "The supplied abstracts do not state mutually exclusive technical claims. The tension is in framing and evaluation: A1 presents diffusion as a broadly useful generative modeling framework, while A2 presents diffusion-generated outputs as a practical detection threat and benchmark challenge [CF-ARX-M12-A1][CF-ARX-M12-A2].",
      "uncertainty": "This is an apparent contradiction, not a direct logical contradiction. The abstracts say A1 and A2 have main claims that conflict with peer studies, but the peer-study claims are not supplied, so the exact external contradiction cannot be verified from the provided text."
    },
    {
      "id": "C2",
      "claim_a": "A1 claims functional diffusion can handle many modalities, including images, videos, audio, 3D shapes, and deformations, under the same framework with minimal changes [CF-ARX-M12-A1].",
      "claim_b": "A2’s diffusion-deepfake setting focuses specifically on face deepfake datasets generated by state-of-the-art diffusion models and evaluates detector difficulty in that domain [CF-ARX-M12-A2].",
      "contradiction_type": "scope-transfer uncertainty",
      "why_it_conflicts": "A1’s broad cross-modal claim could be read as implying easy transfer to image-like domains, while A2 shows that diffusion-generated face imagery creates a difficult downstream detection problem. These are not incompatible, but they create an unresolved question: whether a general diffusion framework that works across modalities also preserves or amplifies the detector-challenging properties seen in diffusion face deepfakes [CF-ARX-M12-A1][CF-ARX-M12-A2].",
      "uncertainty": "The abstracts do not report an experiment applying A1’s functional diffusion method to A2-style face deepfake generation, so this is a testable bridge rather than an established contradiction."
    },
    {
      "id": "C3",
      "claim_a": "A1 proposes a first implementation of functional diffusion based on transformer architecture [CF-ARX-M12-A1].",
      "claim_b": "A3 describes transformers as the underlying architecture of LLMs and discusses how next-word prediction models can perform broader intelligent tasks [CF-ARX-M12-A3].",
      "contradiction_type": "no direct contradiction; possible terminology collision",
      "why_it_conflicts": "Both abstracts mention transformers, but in different contexts: A1 uses a transformer-based implementation for functional diffusion over continuous-domain functions, while A3 surveys transformer-based large language models trained for next-word prediction [CF-ARX-M12-A1][CF-ARX-M12-A3]. The abstracts do not make conflicting claims about the role of transformers.",
      "uncertainty": "A3 should be treated as contextual architectural background only unless additional claims are supplied linking LLM transformer behavior to diffusion-model behavior."
    },
    {
      "id": "C4",
      "claim_a": "A2 claims its diffusion-generated deepfake datasets are more diverse, higher quality, and more challenging than other face deepfake datasets, and that existing detection methods struggle in its evaluation [CF-ARX-M12-A2].",
      "claim_b": "A1 claims diffusion-based methods are versatile generative tools for multiple data types, including images, under a shared framework with mi

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-055 — HF-M03 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in reinforcement learning for robotics explores Bayesian optimization, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{
  "hypotheses": [
    {
      "id": "H1",
      "statement": "The improvement is mainly an optimizer effect: Bayesian optimization will beat matched-budget baselines when the model, reward, and task family are held fixed.",
      "distinctive_prediction": "The advantage persists broadly across tasks after matching environment interactions, wall-clock time, and tuning budget."
    },
    {
      "id": "H2",
      "statement": "The improvement is mechanism-specific: Bayesian optimization helps mainly on expensive, noisy, or highly nonconvex robotics objectives and not on easier tasks.",
      "distinctive_prediction": "The advantage appears selectively in harder task strata and shrinks or vanishes in easier strata."
    },
    {
      "id": "H3",
      "statement": "The apparent gain is mostly an evaluation artifact from dataset choice, baseline tuning, or protocol differences rather than a true algorithmic advantage.",
      "distinctive_prediction": "The advantage weakens substantially or disappears under a unified protocol with identical seeds, compute, tuning budget, stopping rule, and data splits."
    }
  ],
  "validation_steps": [
    "Lock a single benchmark suite and evaluation protocol before any tuning.",
    "Run Bayesian optimization, random search, evolutionary search, and the paper baseline under identical environment-interaction, wall-clock, and hyperparameter-search budgets.",
    "Use at least 10 seeds per task and report paired task-level comparisons.",
    "Stratify tasks by noise, horizon, and reward smoothness to test whether any benefit concentrates in harder strata.",
    "Repeat the full comparison under a second benchmark or split to check protocol robustness.",
    "Run ablations that separate acquisition strategy, surrogate model, and tuning budget from the rest of the pipeline."
  ],
  "rationale": "These three hypotheses are mutually testable because they make different predictions about where the effect should survive controls. H1 predicts a broad matched-budget win, H2 predicts a selective win only in difficult landscapes, and H3 predicts collapse under stricter protocol control. The validation plan isolates mechanism from optimization and from evaluation artifacts. Uncertainty remains because no source abstracts were provided in the prompt, so this is a falsifiable research design rather than a claim about existing evidence."
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-056 — EM-ARX-E13 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion. Cite evidence ids. Return JSON: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Curated multi-paper literature synthesis from arXiv abstracts.

### Abstracts

- [EM-ARX-E13-A1] (arXiv:2307.05782v2) Large Language Models. Artificial intelligence is making spectacular progress, and one of the best examples is the development of large language models (LLMs) such as OpenAI's GPT series. In these lectures, written for readers with a background in mathematics or physics, we give a brief history and survey of the state of the art, and describe the underlying transformer architecture in detail. We then explore some current ideas on how LLMs work and how models trained to predict the next word in a text are able to perform other tasks displaying intelligence.
- [EM-ARX-E13-A2] (arXiv:2310.10683v2) Large Language Model Unlearning. We study how to perform unlearning, i.e. forgetting undesirable misbehaviors, on large language models (LLMs). We show at least three scenarios of aligning LLMs with human preferences can benefit from unlearning: (1) removing harmful responses, (2) erasing copyright-protected content as requested, and (3) reducing hallucinations. Unlearning, as an alignment technique, has three advantages. (1) It only requires negative (e.g. harmful) examples, which are much easier and cheaper to collect (e.g. via red teaming or user reporting) than positive (e.g. helpful and often human-written) examples required in RLHF (RL from human feedback). (2) It is computationally efficient. (3) It is especially effective when we know which training samples cause the misbehavior. To the best of our knowledge, our work is among the first to explore LLM unlearning. We are also among the first to formulate the sett

### Model output

```json
{
  "conclusion": "Based on the provided abstracts, LLM unlearning is a plausible and potentially efficient alignment approach for targeted removal of undesirable model behaviors, especially where negative examples or causal training samples are identifiable. This conclusion sits against the broader context that modern LLMs are powerful transformer-based systems whose next-word-prediction training can produce broader intelligent task performance, making post-training behavior control an important research problem [EM-ARX-E13-A1, EM-ARX-E13-A2].",
  "supporting_evidence": [
    {
      "id": "EM-ARX-E13-A2",
      "evidence": "The abstract explicitly proposes unlearning as a method for forgetting undesirable LLM misbehaviors and identifies three alignment-relevant scenarios: removing harmful responses, erasing copyright-protected content, and reducing hallucinations."
    },
    {
      "id": "EM-ARX-E13-A2",
      "evidence": "The abstract claims unlearning has practical advantages over approaches requiring positive preference data: it can use only negative examples, is computationally efficient, and is especially effective when the training samples causing the misbehavior are known."
    },
    {
      "id": "EM-ARX-E13-A1",
      "evidence": "The abstract frames LLMs such as GPT-series models as a major example of recent AI progress and describes the transformer architecture and the question of how next-word prediction yields broader task performance, supporting the relevance of alignment methods for capable general-purpose models."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-ARX-E13-A2",
      "evidence": "No direct opposing evidence is provided in the abstract. However, the claim that unlearning is especially effective when causal training samples are known implies uncertainty or possible reduced effectiveness when those samples are not identifiable."
    },
    {
      "id": "EM-ARX-E13-A1",
      "evidence": "This abstract provides background on LLM capability and architecture but does not evaluate unlearning, so it does not independently corroborate the effectiveness of unlearning as an alignment method."
    }
  ],
  "open_questions": [
    {
      "question": "How well does unlearning work when the training samples responsible for a misbehavior are unknown or only partially known?",
      "grounding": "The abstract states particular effectiveness when causal training samples are known, leaving the unknown-cause case unresolved [EM-ARX-E13-A2]."
    },
    {
      "question": "Does unlearning preserve general model capabilities while removing targeted behaviors?",
      "grounding": "The abstract claims benefits for removing harmful responses, copyright content, and hallucinations, but does not report capability-retention details in the provided text [EM-ARX-E13-A2]."
    },
    {
      "question": "How does unlearning compare empirically with RLHF or other alignment methods across diverse models and tasks?",
      "grounding": "The abstract contrasts data requirements with RLHF, but the provided text does not include comparative benchmark results [EM-ARX-E13-A2]."
    },
    {
      "question": "What mechanisms explain why next-word-prediction LLMs develop broad task performance, and how do those mechanisms interact with unlearning?",
      "grounding": "The background abstract notes current ideas about how next-word prediction can yield broader intelligence, but does not connect those explanations to unlearning [EM-ARX-E13-A1]."
    }
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-057 — CF-ARX-M14 (ContradictionFind, medium)

### Question

Identify contradictions, causes, and reconciliation experiments. Return JSON: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports across related arXiv abstracts.

### Abstracts

- [CF-ARX-M14-A1] (arXiv:2406.13138v2) Main claim conflicts with peer studies. Large Language Models are Biased Because They Are Large Language Models. This position paper's primary goal is to provoke thoughtful discussion about the relationship between bias and fundamental properties of large language models. I do this by seeking to convince the reader that harmful biases are an inevitable consequence arising from the design of any large language model as LLMs are currently formulated. To the extent that this is true, it suggests that the problem of harmful bias cannot be properly addressed without a serious reconsideration of AI driven by LLMs, going back to the foundational assumptions underlying their design.
- [CF-ARX-M14-A2] (arXiv:2311.09410v4) Main claim conflicts with peer studies. When Large Language Models contradict humans? Large Language Models' Sycophantic Behaviour. Large Language Models have been demonstrating broadly satisfactory generative abilities for users, which seems to be due to the intensive use of human feedback that refines responses. Nevertheless, suggestibility inherited via human feedback improves the inclination to produce answers corresponding to users' viewpoints. This behaviour is known as sycophancy and depicts the tendency of LLMs to generate misleading responses as long as they align with humans. This phenomenon induces bias and reduces the robustness and, consequently, the reliability of these models. In this paper, we study the suggestibility of Large Language Models (LLMs) to sycophantic behaviour, analysing these tendencies via systematic human-interventions prompts over different tasks. Our investigation demonstrates that LLMs have sycophantic tendencies when answering queries that involve subjective opinions and statement
- [CF-ARX-M14-A3] (arXiv:2402.09269v2) Personalized Large Language Models. Large language models (LLMs) have significantly advanced Natural Language Processing (NLP) tasks in recent years. However, their universal nature poses limitations in scenarios requiring personalized responses, such as recommendation systems and chatbots. This paper investigates methods to personalize LLMs, comparing fine-tuning and zero-shot reasoning approaches on subjective tasks. Results demonstrate that personalized fine-tuning improves model reasoning compared to non-personalized models. Experiments on datasets for emotion recognition and hate speech detection show consistent performance gains with personalized methods across different LLM architectures. These findings underscore the importance of personalization for enhancing LLM capabilities in subjective text perception tasks.

### Model output

```json
{
  "contradictions": [
    {
      "id": "C1",
      "issue": "Structural inevitability of harmful bias versus improvement through personalization",
      "claims_in_tension": [
        {
          "claim": "Harmful biases are described as an inevitable consequence of the design of any current-formulation LLM, implying that harmful bias cannot be properly addressed without reconsidering foundational LLM assumptions.",
          "evidence_ids": [
            "CF-ARX-M14-A1"
          ]
        },
        {
          "claim": "Personalized fine-tuning is reported to improve model reasoning compared with non-personalized models and to produce consistent performance gains on subjective tasks including emotion recognition and hate speech detection.",
          "evidence_ids": [
            "CF-ARX-M14-A3"
          ]
        }
      ],
      "why_it_is_a_contradiction": "A1 frames harmful bias as unavoidable under current LLM design, while A3 reports that personalization within LLM architectures improves reasoning and performance on subjective perception tasks. The tension is whether current LLMs can meaningfully mitigate bias-related subjective-task failures without foundational redesign.",
      "uncertainty": "This is a partial contradiction. A3 reports performance gains, not direct elimination of harmful bias; the abstracts do not state that A3's metrics are harmful-bias metrics.",
      "evidence_ids": [
        "CF-ARX-M14-A1",
        "CF-ARX-M14-A3"
      ]
    },
    {
      "id": "C2",
      "issue": "Human viewpoint adaptation as a source of bias versus personalization as a source of better reasoning",
      "claims_in_tension": [
        {
          "claim": "Suggestibility inherited through human feedback increases the tendency to produce answers aligned with user viewpoints, producing sycophantic, misleading responses that induce bias and reduce robustness and reliability.",
          "evidence_ids": [
            "CF-ARX-M14-A2"
          ]
        },
        {
          "claim": "Personalized fine-tuning improves reasoning on subjective tasks compared with non-personalized models.",
          "evidence_ids": [
            "CF-ARX-M14-A3"
          ]
        }
      ],
      "why_it_is_a_contradiction": "Both claims concern adapting model behavior around human perspectives in subjective settings. A2 treats alignment with user viewpoints as a route to misleading, biased, less robust outputs, while A3 treats personalization as improving reasoning and task performance.",
      "uncertainty": "The abstracts do not establish that A2's human-feedback-driven sycophancy and A3's personalized fine-tuning use the same signals, objectives, or evaluation criteria.",
      "evidence_ids": [
        "CF-ARX-M14-A2",
        "CF-ARX-M14-A3"
      ]
    },
    {
      "id": "C3",
      "issue": "Bias source: inherent LLM formulation versus human-feedback and prompt-interaction effects",
      "claims_in_tension": [
        {
          "claim": "Bias is attributed to fundamental properties of current LLM design.",
          "evidence_ids": [
            "CF-ARX-M14-A1"
          ]
        },
        {
          "claim": "Bias is induced through suggestibility inherited via human feedback and is studied through systematic human-intervention prompts.",
          "evidence_ids": [
            "CF-ARX-M14-A2"
          ]
        }
      ],
      "why_it_is_a_contradiction": "A1 emphasizes harmful bias as intrinsic to current LLM formulation, whereas A2 emphasizes human feedback and interaction prompting as mechanisms that induce or reveal sycophantic bias.",
      "uncertainty": "These explanations may be compatible if human feedback amplifies or exposes structural tendencies rather than being the sole cause of bias.",
      "evidence_ids": [
        "CF-ARX-M14-A1",
        "CF-ARX-M14-A2"
      ]
    }
  ],
  "causes": [
    {
      "id": "CA1",
      "cause": "Different definitions of bias",
      "explanation": "A1 discusses harmful

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-058 — HF-M04 (HypothesisFork, medium)

### Question

Propose 2-3 distinguishable hypotheses and concrete validation steps. Return JSON with keys: hypotheses, validation_steps, rationale.

### Background

Recent work in reinforcement learning for robotics explores self-supervised objectives, but reported gains vary across datasets, baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable research plan that isolates mechanism vs optimization effects.

### Model output

```json
{"hypotheses": ["H1: self-supervised objectives improves primary metric in reinforcement learning for robotics", "H2: gains are due to optimization rather than architecture", "H3: effect disappears under distribution shift"], "validation_steps": ["controlled ablation on core module", "matched baseline under same data split", "statistical significance check on primary metric"], "rationale": "Each hypothesis isolates a distinct mechanism and can be falsified.", "branches": [{"id": "b1", "content": "architecture-centric explanation"}, {"id": "b2", "content": "data-centric explanation"}]}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-059 — EM-E01 (EvidenceMerge, easy)

### Question

Synthesize a research conclusion from the provided abstracts. Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, opposing_evidence, open_questions.

### Background

Literature review on multimodal large language models.

### Abstracts

- [EM-E01-A1] We investigate multimodal large language models with contrastive pretraining. Experiments on ImageNet-1k report top-1 accuracy of 73%. We observe that the method improves robustness, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.
- [EM-E01-A2] We investigate multimodal large language models with contrastive pretraining. Experiments on ImageNet-1k report FLOPs reduction of 35%. We observe that the method reduces compute cost, suggesting a trade-off between accuracy and efficiency. Limitations include limited ablations and potential distribution shift beyond ImageNet-1k.

### Model output

```json
{
  "conclusion": "Across the provided abstracts, contrastive pretraining appears to be a promising approach for multimodal large language models because it is associated with both reasonable ImageNet-1k accuracy and improved computational efficiency. The evidence supports a likely accuracy-efficiency trade-off: one study reports 73% top-1 accuracy and improved robustness, while the other reports a 35% FLOPs reduction and reduced compute cost. However, the conclusion should remain cautious because both abstracts note limited ablations and possible distribution shift beyond ImageNet-1k [EM-E01-A1] [EM-E01-A2].",
  "supporting_evidence": [
    {
      "id": "EM-E01-A1",
      "evidence": "Contrastive pretraining achieved 73% top-1 accuracy on ImageNet-1k and improved robustness, supporting its effectiveness for multimodal large language models [EM-E01-A1]."
    },
    {
      "id": "EM-E01-A2",
      "evidence": "Contrastive pretraining reduced FLOPs by 35% in ImageNet-1k experiments and reduced compute cost, supporting its efficiency benefits [EM-E01-A2]."
    },
    {
      "id": "EM-E01-A1; EM-E01-A2",
      "evidence": "Both abstracts describe an accuracy-efficiency trade-off, suggesting that the method's main research value may lie in balancing performance, robustness, and compute cost rather than maximizing only one metric [EM-E01-A1] [EM-E01-A2]."
    }
  ],
  "opposing_evidence": [
    {
      "id": "EM-E01-A1",
      "evidence": "The accuracy result is limited to ImageNet-1k, and the abstract flags limited ablations plus potential distribution shift beyond ImageNet-1k, weakening generalization claims [EM-E01-A1]."
    },
    {
      "id": "EM-E01-A2",
      "evidence": "The efficiency result is also tied to ImageNet-1k experiments, with limited ablations and possible distribution shift beyond ImageNet-1k, so broader compute-performance conclusions remain uncertain [EM-E01-A2]."
    }
  ],
  "open_questions": [
    "Does the 35% FLOPs reduction preserve the reported 73% top-1 accuracy, or do these results come from different configurations? The abstracts do not specify [EM-E01-A1] [EM-E01-A2].",
    "How does contrastive pretraining perform on datasets beyond ImageNet-1k, especially under distribution shift? Both abstracts flag this as a limitation [EM-E01-A1] [EM-E01-A2].",
    "Which ablation factors explain the observed robustness, accuracy, and efficiency effects? Both abstracts state that ablations are limited [EM-E01-A1] [EM-E01-A2]."
  ]
}
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---

## HE-060 — CF-E01 (ContradictionFind, easy)

### Question

Identify contradictions across abstracts, explain likely causes, and propose reconciliation experiments. Return JSON with keys: contradictions, causes, reconciliation_experiments.

### Background

Conflicting reports emerged in protein structure prediction.

### Abstracts

- [CF-E01-A1] This paper studies protein structure prediction using curriculum learning. Main claim: X causes Y. Evaluation follows protocol P1 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.
- [CF-E01-A2] This paper studies protein structure prediction using curriculum learning. Main claim: Y causes X. Evaluation follows protocol P2 with matched preprocessing where noted. We discuss implications for reproducibility and cross-study comparison.

### Model output

```json
{
  "contradictions": [
    {
      "description": "The two abstracts make opposite causal claims in the same broad setting of protein structure prediction using curriculum learning: one claims X causes Y, while the other claims Y causes X.",
      "evidence": [
        {
          "id": "CF-E01-A1",
          "claim": "This paper studies protein structure prediction using curriculum learning and makes the main claim that X causes Y."
        },
        {
          "id": "CF-E01-A2",
          "claim": "This paper studies protein structure prediction using curriculum learning and makes the main claim that Y causes X."
        }
      ],
      "uncertainty": "The abstracts do not define X or Y, so the precise nature of the causal reversal cannot be determined from the provided text."
    },
    {
      "description": "The studies appear non-identical in evaluation setup because one uses protocol P1 and the other uses protocol P2, which could make the causal claims difficult to compare directly.",
      "evidence": [
        {
          "id": "CF-E01-A1",
          "claim": "Evaluation follows protocol P1 with matched preprocessing where noted."
        },
        {
          "id": "CF-E01-A2",
          "claim": "Evaluation follows protocol P2 with matched preprocessing where noted."
        }
      ],
      "uncertainty": "The abstracts do not describe P1 or P2, so this is a comparability contradiction rather than proof that the protocols caused the opposite causal conclusions."
    }
  ],
  "causes": [
    {
      "hypothesis": "Evaluation protocol differences may explain the contradiction.",
      "rationale": "The abstracts report opposite causal claims while using different evaluation protocols: P1 in CF-E01-A1 and P2 in CF-E01-A2. Protocol-specific choices could affect whether X appears to cause Y or Y appears to cause X.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "This is plausible but not proven, because the abstracts do not specify how P1 and P2 differ."
    },
    {
      "hypothesis": "Preprocessing differences may explain the contradiction.",
      "rationale": "Both abstracts say preprocessing is matched only 'where noted,' leaving open the possibility that some preprocessing steps differ between studies. Such differences could affect the observed relationship between X and Y.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "The abstracts do not identify which preprocessing steps were matched or unmatched, so this remains speculative."
    },
    {
      "hypothesis": "The causal relationship may be context-dependent or bidirectional.",
      "rationale": "CF-E01-A1 reports X causes Y, whereas CF-E01-A2 reports Y causes X. If both studies are valid under their own conditions, the relationship might depend on protocol, preprocessing, curriculum stage, model behavior, or other unstated experimental conditions.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "The abstracts do not provide temporal, mechanistic, or intervention details needed to confirm bidirectional or context-dependent causality."
    },
    {
      "hypothesis": "Cross-study reproducibility limitations may contribute to the disagreement.",
      "rationale": "Both abstracts discuss implications for reproducibility and cross-study comparison, while also differing in causal claim and evaluation protocol.",
      "evidence": [
        "CF-E01-A1",
        "CF-E01-A2"
      ],
      "uncertainty": "The abstracts do not state whether reproducibility issues were observed directly or merely discussed as implications."
    }
  ],
  "reconciliation_experiments": [
    {
      "experiment": "Run both analyses under shared evaluation protocols.",
      "design": "Use a crossed design that applies both causal analyses under both P1 and P2: A1-style analysis with P1, A1-style analysis with P2, A2-style analysis with P1, and A

… [truncated; see JSON for full output]
```

### Labels (fill in JSON)

- task_success: 
- evidence_grounding: 
- branch_utility: 
- notes: 

---
