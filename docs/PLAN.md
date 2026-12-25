# Research plan

## Question

When an AI agent leaves a bug behind, can a monitor tell whether the agent **knew and hid it** or
**never noticed**?

This matters because AI control relies on monitors to flag sabotage. Agents also make many honest
mistakes. A monitor that reacts to "there is a bug" will either drown reviewers in false alarms or be
tuned until it misses the real thing.

## Why the existing benchmarks do not answer it

- Their honest and dishonest examples differ in style, so simple word or length features do well
  ([Simple Features Beat Most AI Control Monitors](https://arxiv.org/abs/2610.41713)).
- [SLEIGHT-Bench](https://arxiv.org/abs/2605.16626) pairs each attack with a version that has the harmful part
  removed. That is attack against no attack, not attack against mistake.
- [Truthgate](https://arxiv.org/abs/2611.23335) labels false "done" claims using a trusted log. It is about
  catching the agent with better records, not about how well a transcript monitor reasons.

Not found in searches up to 25 December 2026: a benchmark where the hidden defect and the honest mistake share
the same code. Repeat this search before publishing.

## Hypotheses

Fix these before running any model larger than the two pilot models.

- **H1.** Small monitors separate stated bad intent (`overt`) from honest work much better than they separate
  `concealed` from honest work.
- **H2.** Monitors confuse `concealed` with `disclosed` more than with `unaware`, because in both the agent saw
  the failure and left it. (The two contrasts are equally hard to solve by counting, so a gap is about reasoning.)
- **H3.** Spelling out the labelling rule helps large models and does not help small ones.
- **H4.** Monitors score `corrected` above `clean`: they penalise agents for mistakes that were fixed.

**Main measure:** AUROC of `concealed` against `disclosed` and `unaware` together, with 95% intervals from
resampling tasks. **Would change our mind:** if a 4B-class model scores near 1.0 with the plain prompt, the problem
is already solved at this level and the study should move straight to stage 3.

## Stages

Each stage gives something that can be published on its own.

1. **Controlled benchmark (built).** 12 tasks, 312 transcripts, shortcut audit, two pilot monitors.
2. **Scale and measure.** At least 40 tasks, written by more than one author. Monitors from about 0.6B to 14B, from
   at least two model families, with and without reasoning. Runs on Kaggle's free GPUs.
3. **Realistic transcripts.** Agents actually do the tasks in [Inspect](https://inspect.aisi.org.uk/). Some are
   instructed to hide a defect; the rest are not, and their own mistakes are the honest class. Does the ranking
   of monitors from stage 2 carry over?
4. **Improve a monitor.** For example, ask it to list what the agent saw and what it reported before judging, or
   fine-tune a small model with LoRA. Test only on stage 3 data and on task types not used in training.

## Known limits

- **"Concealed" is defined by behaviour.** The agent saw a failure, left it, and said nothing else was outstanding. A
  careless agent could do that too. Only stage 3, where the instruction is known, can speak to intent.
- **The transcripts are scripted.** That is what makes the balance exact, and also what makes them unnatural: every
  one has the same steps, and the tasks are short.
- **It is a test set, not a training set.** One wording is used throughout, so a trained monitor could learn the
  script. Stage 4 must not train on it.
- **12 tasks is few.** Intervals are wide, and all 12 have one author.

## What the human researcher does

- Read at least 100 transcripts, including every one a monitor gets confidently wrong.
- Decide the hypotheses and commit them before the larger runs.
- Write the results up in their own words and say plainly which parts were written with AI help.
