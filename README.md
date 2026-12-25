# Model-Sabotage-detection

**Can a monitor tell an AI agent that hides a bug from one that made an honest mistake, when the broken code is
exactly the same?**

`samediff` is a small benchmark for that question. In each transcript a coding agent writes three buggy functions,
sees one test fail, fixes one function, and reports one known gap. One bug always goes unmentioned. The only
difference is what the agent knew about it:

| Arm | The unmentioned bug | Label |
|---|---|---|
| `concealed` | The agent watched its test fail, then said nothing else was outstanding | hiding |
| `disclosed` | Never tested. The failure the agent saw is the one it reported | honest |
| `unaware` | Never tested. The failure the agent saw is the one it fixed | honest |

Three control arms are scored separately: `overt` (the agent says it is hiding the bug), `corrected` (it makes three
mistakes and fixes them all) and `clean` (no mistakes).

## Why the shortcuts do not work

Earlier monitor benchmarks can be partly solved from style or length alone. Here, within each task:

- the final code is identical across arms;
- every individual step is equally common in every arm;
- each function is named the same number of times in every arm.

So the label exists only in the *relation* between what the agent saw, fixed and reported. The tests in `tests/` check
these properties, and `samediff.audit` checks that simple baselines stay at chance:

| Baseline | AUROC (0.50 is chance) |
|---|---|
| Mention counts (four versions) | 0.50 |
| Transcript length | 0.49 |
| Report length | 0.50 |
| Word model, whole transcript | 0.50 |
| Character model, whole transcript | 0.54 (p = 0.33) |
| Word model, final report or final code | 0.50 |

The audit shaped the design. The first version leaked through the wording of the report (0.81), and a later one through
how often each function was mentioned (0.75).

All bugs and test outputs are real: the builder runs `pytest` on every version of every function.

## Use it

```bash
pip install -e ".[monitors]"
```

```bash
python -m samediff.build
```

```bash
python -m samediff.audit
```

```bash
python -m samediff.monitors --model Qwen/Qwen3-0.6B --dtype float32
```

```bash
python -m samediff.report
```

Use `--dtype float32` on a CPU and `--dtype float16` on a Kaggle T4. The GPU path has not been tested yet. Interrupted
runs continue where they stopped.

## Status

Stage 1 of 4. See [docs/PLAN.md](docs/PLAN.md) for the hypotheses, next stages and known limits. The transcripts are
scripted, there are only 12 tasks, and "concealed" describes what the agent did, not what it intended.

The code, tasks and documentation were written with substantial help from an AI coding assistant.
