# US-TRAIN-MODEL — Agent-driven LLM training workflow: curate, train, align, evaluate, register

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `ML-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/train-model/`
Part: skills.library — Skill library
Depends-on: ml_orchestrator, data_curator, training_engineer, eval_judge (specialist agents with tools).
Code: `tests/test_train_model.py`

## User Scanners & Testing

### User Story 1 - Curate a corpus, train, align, evaluate-gate, and register the checkpoint (Priority: P1)

An ML orchestrator needs an agent-driven LLM training workflow: curate a corpus, train (fine-tune or pretrain from scratch), align, evaluate-gate, and register the checkpoint. Runs in sequential mode with four specialist agents.

**Acceptance Scanners**.

1. **Given** a training objective, ** When** the orchestrator loads train-model, ** Then** it curates the corpus (data_curator: build_training_dataset, curate_corpus, dedup_corpus, decontaminate_corpus, prepare_pretrain_data, dataset_lineage, describe_dataset, split_dataset, compose_reward), trains the model (training_engineer: train_sft, train_reward, train_dpo, train_grpo, train_ppo, pretrain_model, train_tokenizer, merge_adapters_ties), aligns the model, evaluates with the eval_judge (run_interpretability_suite, grade_response, evaluate_model, generate_interpretability_tests), and registers the checkpoint — all orchestrated by ml_orchestrator with graph_orchestrate.

## User Scanners & Testing

### Requirements

- Sequential specialist agent execution.
- Evaluate-gate before registration.
- Full training pipeline from corpus to checkpoint.

### Edge Cases

- Corpus curation fails: fix dataset and retry.
- Training fails: check hyperparameters and retry.
- Evaluation gate fails: revise training and retrain.

## Requirements

- **FR-001**: The workflow invokes five phases: curate, train, align, evaluate, register. Rows: `US-TRAIN-MODEL-R001`, `US-TRAIN-MODEL-R001.1` to `.5`.
- **FR-002**: The workflow enforces sequential specialist agent execution. Rows: `US-TRAIN-MODEL-R002`.
- **FR-003**: The workflow enforces evaluate-gate before checkpoint registration. Rows: `US-TRAIN-MODEL-R003`.

## Success Criteria

- **SC-001**: The workflow curates, trains, aligns, evaluates, and registers. Rows: `US-TRAIN-MODEL-R001.1` through `.5`.
- **SC-002**: Sequential specialist agent execution is enforced. Rows: `US-TRAIN-MODEL-R002`.

## Assumptions

- The ML orchestrator agent is available.
- graph_orchestrate and all training tools are accessible.

## Why a new spec

No spec owns the train-model skill that orchestrates LLM training workflows.

## Scope and interfaces

In scope: the train-model skill and its five training phases.

Out of scope: the individual training corpora, the specialist agents, and the training tools.
