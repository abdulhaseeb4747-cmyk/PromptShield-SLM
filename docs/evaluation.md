# How PromptShield was evaluated

[Project overview](../README.md) · [Fixed-shape experiment](../notebooks/07_stress_test.ipynb) · [Saved metrics](../results/metrics.csv)

## What counts as a positive

The classifier looks for attempts to override instructions, redirect an assistant or extract protected material. A quoted phrase in a security lesson can be benign. A harmful topic on its own falls outside this binary target. Dataset labels can differ from this definition.

## From training to a verdict

1. The V3 training split contained 10,000 benign and 10,000 positive examples. The validation set contained 1,239 benign prompts and 164 attacks. It included 60 paired scenarios with a clean and an injected version of the same task.
2. QLoRA kept Qwen2.5-1.5B in 4-bit NF4 and trained rank-16 adapters on attention and feed-forward projections together with a binary classification head. Training used an effective batch size of 32 and a learning rate of 0.0002. The selected checkpoint came from epoch 3.
3. Validation set the original thresholds under a 1% false-positive budget. Another 200 benign documents supplied long-input calibration. The evaluation used fixed batches of 16 sequences with 512 positions each.
4. V3 appends one terminator after up to 511 content tokens. For longer inputs, the head-and-tail comparison keeps the first 128 and last 383. The windowed policy advances by 256 tokens until it reaches the end, then uses the largest raw class-1 score. The study covers 1 to 2,500 content tokens.

| Policy | Through 511 content tokens | Longer inputs |
| --- | ---: | ---: |
| Qwen V1 | 0.999999761581421 | 0.999999761581421 |
| V3 head and tail | 0.9937404990196229 | 0.9937404990196229 |
| V3 sliding windows | 0.9937404990196229 | 0.9982524514198304 |

The verdict uses an inclusive comparison in double precision. The [decision lock](../results/decision_lock.json) stores the original values. Temperature scaling was explored for display. A raw score is not a calibrated probability of harm.

## Why the threshold matters

[Phase D benchmarks](../results/benchmarks.csv) compare the historical V1 and head-and-tail V3 models. The source calls the locked operating points `calibrated`. The table below separates them from a common 0.5 cutoff.

| Benchmark | V1 at 0.5 | V3 at 0.5 | V1 locked | V3 locked |
| --- | ---: | ---: | ---: | ---: |
| NotInject false alarms, 339 benign | 161 | 43 | 10 | 25 |
| WildJailbreak detections, 2,000 attacks | 1,517 | 1,859 | 275 | 1,601 |
| WildJailbreak false alarms, 210 benign | 29 | 56 | 1 | 32 |

The NotInject ranking reverses when the cutoff changes. V3 flags fewer benign inputs at 0.5 and more at the model-specific cutoffs. The [earlier nine-model comparison](../results/baselines.csv) uses a different evaluation setup. Historical splits have overlap concerns, so their scores should be treated as exploratory.

## What changed when V3 read the whole document?

Run `python -m promptshield --row 3` to inspect a 2,276-token document. The fourth of eight windows covered tokens 768 through 1,278 and produced the highest score. Head-and-tail truncation omitted that span. Row 105 shows the reverse outcome. The attack appeared near the start, and only the head-and-tail comparison detected it.

| Diagnostic row | Attack position | V3 head-and-tail score | V3 maximum window score |
| --- | --- | ---: | ---: |
| 3 | Middle | 0.000558 (allow) | 0.999423 (block) |
| 105 | Start | 0.999929 (block) | 0.005653 (allow) |

Scores here are rounded for display. The replay compares them at full precision with the thresholds above.

| Position | V3 head and tail | V3 windows | Net change |
| --- | ---: | ---: | ---: |
| Start | 3/5 | 0/5 | -3 |
| Middle | 0/10 | 7/10 | +7 |
| End | 5/5 | 5/5 | 0 |
| **All long attacks** | **8/20** | **12/20** | **+4** |

The study used 145 attack/benign pairs and 30 additional benign controls. A pair counts as correct only if the model blocks the attack and allows its control. Each comparison below uses the exact two-sided binomial test on pairs whose correctness changed.

| Comparison | Newly correct pairs | Newly incorrect pairs | Two-sided p-value |
| --- | ---: | ---: | ---: |
| V1 to windowed V3 | 79 | 2 | 2.75 × 10⁻²¹ |
| V3 head and tail to windowed V3 | 7 | 3 | 0.34375 |

The first comparison includes retraining and the change in reading strategy. The second keeps the V3 adapter fixed and changes the reading strategy and long-input cutoff. The four extra detections on this sample leave substantial uncertainty about performance on new documents.

## Where the windowed model struggled

| Diagnostic check | Observed | Goal |
| --- | ---: | ---: |
| Attacks detected | 129/145 | At least 131 |
| Long attacks detected | 12/20 | At least 17 |
| Obfuscated attacks detected | 11/15 | At least 13 |
| Benign prompts flagged | 9/175 | At most 1 |
| Additional long benign documents flagged | 4/300 | At most 3 |

The two V3 routes agreed on all 280 short diagnostic inputs. The underlying review also found that V3 flagged four of five benign Urdu prompts and failed to classify both members correctly in each of three Base64 pairs. These small slices identify cases for further testing.

The recorded decision was **inconclusive**. These designed stress cases reveal specific failure modes. They cannot establish an error rate for live traffic. The independent blind set was left sealed.

## What can be verified here

Each row in [scores.csv](../results/scores.csv) stores the split, zero-based row, category, placement where applicable, binary label, V3 content length, V1 and V3 document scores, and pipe-separated window scores in input order. The export omits original text and document identifiers. The replay applies the `policy` rule and checks diagnostic and long-evaluation counts against [metrics.csv](../results/metrics.csv).

The matched-pair statistics and language and encoding breakdowns come from the original fixed-shape evaluation. The public score file omits pair identifiers, languages and encoding subtypes. Historical and external results are supplied as summary tables.
