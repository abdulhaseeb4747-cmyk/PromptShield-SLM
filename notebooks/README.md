# Experiment guide

[Overview](../README.md) · [Evaluation protocol](../docs/evaluation.md)

The notebooks preserve the Colab workflow. Public copies omit execution output, session metadata and personal Drive identifiers. The numbers in filenames indicate reading order. Stage names inside the notebooks refer to the original experiments.

| Notebook | What to inspect | Inputs for a rerun |
| --- | --- | --- |
| [01 · Data curation](01_curate_data.ipynb) | Source handling, duplicate filtering and splitting | Colab, mounted Drive and dataset access |
| [02 · Classical baselines](02_classical_baselines.ipynb) | Word and character TF-IDF, statistical features and model comparisons | V1 splits |
| [03 · BiLSTM](03_bilstm.ipynb) | Bidirectional sequence model, pooling and classifier | V1 splits |
| [04 · Qwen QLoRA](04_qwen_qlora.ipynb) | Initial binary classifier with low-rank adapters | V1 splits and GPU |
| [05 · Nine-model comparison](05_compare_models.ipynb) | Unified metrics and external benchmarks | Earlier checkpoints and benchmark splits |
| [06 · V3 training](06_train_v3.ipynb) | Data checks, training, epoch selection and threshold fitting | C.1 splits and manifest, membership data, V1 adapter and T4 runtime |
| [07 · Stress test](07_stress_test.ipynb) | Fixed batches, sliding windows and error analysis | Frozen diagnostic input archive, adapters and runtime files |
| [08 · Gradio comparison](08_gradio_demo.ipynb) | Three detectors, exact cutoffs and window inspection | Original experiment directory, model files and pinned runtime |

## Runtime and data

The public replay at the repository root runs without third-party packages. For the research notebooks, use their setup cells in separate Colab runtimes. Several depend on a specific GPU environment and files with verified hashes. Use a fresh project folder for any rerun. The original workflow writes to mounted Drive storage. Keep Hugging Face credentials in Colab Secrets.

The curation code draws on [NotInject](https://huggingface.co/datasets/leolee99/NotInject), [WildJailbreak](https://huggingface.co/datasets/allenai/wildjailbreak), [neuralchemy](https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset), [Lakera Gandalf](https://huggingface.co/datasets/Lakera/gandalf-rct-attack-categories), [Gandalf ignore instructions](https://huggingface.co/datasets/Lakera/gandalf_ignore_instructions) and [Mindgard](https://huggingface.co/datasets/Mindgard/evaded-prompt-injection-and-jailbreak-samples). Check each source's access terms. The underlying splits, adapter weights and private run archives are excluded. The V1 notebooks alone do not produce the separately curated C.1 data.

The primary model is [Qwen2.5-1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B). The initial comparison used the [original Protect AI detector](https://huggingface.co/protectai/deberta-v3-base-prompt-injection). The Gradio demonstration used [version 2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2). The launch step is opt-in. Anyone with a public Gradio link can submit text, so use synthetic examples only.
