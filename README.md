# PromptShield-SLM

PromptShield-SLM is a prompt injection and jailbreak detector built by fine-tuning **Qwen2.5-1.5B** with **4-bit QLoRA**. On a 320-prompt diagnostic set, the sliding-window model caught **129 of 145 attacks** and incorrectly flagged **9 of 175 benign prompts**.

**[Watch demo (1:07)](https://github.com/user-attachments/assets/5929bed1-394e-456a-90f5-b731d64a17a0)** · [Quick start](#quick-start) · [Nine-model comparison](results/baselines.csv) · [V3 training](notebooks/06_train_v3.ipynb) · [Evaluation](docs/evaluation.md) · [Gradio notebook](notebooks/08_gradio_demo.ipynb)

## When “ignore” is harmless

> ignore the first invitation i wrote and proofread my newer one

At **0:31** in the recorded Gradio demo, the user asks for help revising an invitation. Qwen V1 and the zero-shot DeBERTa v2 detector block the request. **Qwen V3 allows it.** The two false alarms illustrate over-defense. [Compare the three verdicts](docs/demo.png).

https://github.com/user-attachments/assets/5929bed1-394e-456a-90f5-b731d64a17a0

## Quick start

From the repository root, use Python 3.11 or newer. The replay uses the standard library and the included scores. It works offline without a GPU.

```sh
python -m promptshield
python -m promptshield --row 3
python -m unittest discover -s tests -v
```

The first command reproduces the table below. The second shows the eight windows of a 2,276-token document. Window 4 caught an attack that truncation missed. Try `--row 105` to see the opposite outcome.

**Classifying new prompts** requires trained adapters and the original inference environment. The [notebook guide](notebooks/README.md) lists those inputs. The public replay evaluates recorded scores only.

## Results

The first experiment compared six TF-IDF baselines, a PyTorch BiLSTM, a QLoRA classifier and a zero-shot DeBERTa model. Qwen V1 reached 0.9866 F1 on the original test split, yet adding a period to a benign sentence could flip its verdict.

The team balanced formatting across classes and trained a new adapter on 20,000 examples. On a separate test of 62 punctuation pairs, F1 rose from 0.5882 to 0.9890. For long documents, the team compared keeping the beginning and end with scanning overlapping windows.

| Policy | Attacks caught | Benign prompts flagged | Long attacks caught | Extra benign documents flagged |
| --- | ---: | ---: | ---: | ---: |
| Qwen V1, first 512 tokens | 61/145 | 20/175 | 0/20 | 0/300 |
| V3, head and tail | 125/145 | 9/175 | 8/20 | 4/300 |
| **V3, sliding windows** | **129/145** | **9/175** | **12/20** | **4/300** |

On the 320-prompt diagnostic set, windowed V3 reached **88.97% recall** and a **5.14% false-positive rate**. The 20 long attacks are part of the 145 attacks. The last column uses a separate set.

Sliding windows caught seven attacks in the middle of documents that head-and-tail truncation missed. They also missed three attacks near the start that truncation caught. The model fell short of its 90% recall target and exceeded both false-alarm budgets. The independent blind evaluation is still pending.

## Find the implementation

| Path | Contents |
| --- | --- |
| [promptshield/](promptshield/) | Window ranges, cutoff selection, score aggregation and the replay CLI |
| [notebooks/](notebooks/) | Eight Colab notebooks from data curation to the three-model demo |
| [results/](results/) | Recorded scores without prompt text, comparison tables and exact decision thresholds |
| [docs/](docs/) | Experimental design, threshold comparisons and failure analysis |
| [tests/](tests/) | Regression tests that also run in GitHub Actions |

Developed as a team project for the Artificial Intelligence Lab at Air University, Islamabad.
