# Plan: Sampling Distributions and the Standard Error

## Reader
- Level: first-year undergraduate, has met mean and standard deviation, no calculus needed.
- Goal: explain and compute the standard error; know when the normal approximation holds;
  avoid the two classic mistakes (SE vs SD, sample size vs bias).
- Exam format: short computations plus one-paragraph explanations.

## Source map

| File | Chapter | Source pages | Key ideas (must all be taught) | Figures to redraw | Formulas |
|---|---|---|---|---|---|
| content/00-start-here.md | Start here | - | mental model: a statistic is a draw from its sampling distribution | - | - |
| content/01-samples.md | Samples and their statistics | S1 p.2-3 | population, sample, parameter, statistic, sampling variability; sampling distribution; mean of x̄ = μ; unbiased estimator; dice example | - | E(x̄) = μ |
| content/02-standard-error.md | The standard error | S1 p.4-6 | SE = σ/√n; quadrupling n halves SE; worked example σ=12, n=36 and 144; CLT, n ≥ 30 rule of thumb and skew caveat; 95% within 1.96 SE; SE vs SD; larger n does not remove bias | p.6 histograms n=4 vs n=36 | SE = σ/√n; μ ± 1.96 SE |

Skipped: S1 p.1 (title and logistics).

## Dependencies
population/sample → statistic varies → sampling distribution → its centre (unbiased) → its
spread (SE) → its shape (CLT) → using it (95% band).

## Course conventions and notation
- x̄ for the sample mean, μ and σ for population mean and SD, n for sample size (S1 p.2, p.4).
- "Standard error" always means the SD of the sampling distribution of x̄ (S1 p.4).
