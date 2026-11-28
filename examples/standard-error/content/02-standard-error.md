# The standard error {tag="Chapter 2 · Slides 4-6"}

:::tagline
"Four times the data buys you only half the error."
:::

Chapter 1 showed that sample means centre on $\mu$ and bunch closer to it as samples grow.
This chapter puts a number on that bunching, describes the shape of the pile, and turns both
into a practical statement about how far one sample mean is likely to be from the truth.

## How far a sample mean typically misses {#standard-error}

:::intuition Why spread is the useful number
Knowing that $\bar{x}$ is right on average is cold comfort when you only have one sample. What
you need is the typical size of the miss. That is the spread of the sampling distribution, and
it has its own name [[S1 p.4]].
:::

:::definition Standard error
The **standard error** (SE) of the sample mean is the standard deviation of its sampling
distribution: the typical distance between a sample mean and the population mean [[S1 p.4]].
:::

:::formula Standard error of the mean
$$ SE = \frac{\sigma}{\sqrt{n}} $$
- $SE$: standard error of $\bar{x}$, in the units of the data
- $\sigma$: standard deviation of the population (how spread out individuals are)
- $n$: sample size
Read aloud: the standard error is the population standard deviation divided by the square root of the sample size.
:::

Two forces set the standard error. More variable individuals (larger $\sigma$) make sample
means more variable too. Larger samples (larger $n$) average more of that variation away. The
square root is the surprise: because of it, [quadrupling the sample size only halves the
standard error]{.pink} [[S1 p.4]]. Precision is expensive; to cut the typical miss by a factor of
10 you need 100 times as much data.

:::tr
**Standard error (SE = σ/√n):** এটি বলে একটি sample mean সাধারণত μ থেকে কতটা দূরে থাকে। σ বড় হলে SE বড় হয়; n বড় হলে SE ছোট হয়। কিন্তু √n থাকার কারণে sample size ৪ গুণ করলে SE মাত্র অর্ধেক হয়, আর ভুল ১০ ভাগের ১ ভাগ করতে ১০০ গুণ বেশি ডেটা লাগে।
:::

:::steps Worked example: σ = 12
1. Take the case in the lecture: $\sigma = 12$ and $n = 36$ [[S1 p.4]].
   Why: the formula needs only these two numbers.
2. Compute $\sqrt{36} = 6$, so $SE = 12/6 = 2$.
3. Quadruple the sample to $n = 144$: $\sqrt{144} = 12$, so $SE = 12/12 = 1$ [[S1 p.4]].
   Why: four times the data, half the standard error, exactly as the square root predicts.
:::

:::figure Larger samples pile their means more tightly around μ; the centre does not move.
<svg viewBox="0 0 680 250" role="img" aria-labelledby="se1t se1d">
  <title id="se1t">Sampling distributions for n = 4 and n = 36</title>
  <desc id="se1d">Two curves centred on the same population mean. The curve for n = 36 is three times narrower and taller than the curve for n = 4, because the standard error falls by the square root of 9.</desc>
  <path d="M40 210H640" class="stroke-muted" stroke-width="1" fill="none"/>
  <path d="M340 40V214" class="stroke-muted" stroke-width="1" stroke-dasharray="4 4" fill="none"/>
  <path d="M40 210C200 210 260 158 340 158S480 210 640 210" class="stroke" stroke-width="1.5" fill="none"/>
  <path d="M220 210C300 210 310 54 340 54S380 210 460 210" class="stroke-accent" stroke-width="2.5" fill="none"/>
  <text x="340" y="234" text-anchor="middle" class="t">μ</text>
  <text x="520" y="180" class="t-muted">n = 4: wide</text>
  <text x="372" y="70" class="t-accent">n = 36: SE three times smaller</text>
</svg>
:::

The lecture's histograms show the same thing with simulated samples of size 4 and 36 [[S1 p.6]]:
both piles sit over the same centre, and the $n = 36$ pile is about a third as wide, since
$\sqrt{36}/\sqrt{4} = 3$.

:::tabs Same population, three sample sizes (σ = 12)
+++ n = 4
$SE = 12/\sqrt{4} = 6$. A single sample mean typically lands about 6 units from $\mu$; misses of
12 (two standard errors) are not rare.
+++ n = 36
$SE = 12/\sqrt{36} = 2$ [[S1 p.4]]. Nine times the data of $n = 4$, so the typical miss is a
third as large ($\sqrt9 = 3$).
+++ n = 144
$SE = 12/\sqrt{144} = 1$ [[S1 p.4]]. Four times the data of $n = 36$ halves the typical miss
again: from 2 to 1.
:::

:::check
Q: A population has $\sigma = 20$. What is the SE for $n = 25$, and what sample size gives SE = 2?
A: $SE = 20/\sqrt{25} = 4$. For SE = 2 you need $\sqrt{n} = 10$, so $n = 100$: four times the data to halve the SE [[S1 p.4]].
:::

## The shape: the central limit theorem {#clt}

:::intuition Why the shape matters
Spread tells you the typical miss; shape tells you how likely a big miss is. If the pile of
sample means is bell-shaped, the normal curve gives those chances directly.
:::

:::theorem Central limit theorem
For large samples, the sampling distribution of $\bar{x}$ is approximately normal, whatever the
shape of the population [[S1 p.5]].
:::

In words: even if individual values are lopsided (incomes, waiting times), their averages
come out bell-shaped once samples are big enough. A common rule of thumb is $n \ge 30$, but
strongly skewed populations need more [[S1 p.5]]. Treat 30 as a starting point, not a law.

:::tr
**Central limit theorem:** population-এর আকৃতি যেমনই হোক (বাঁকা বা অসমান), sample বড় হলে sample mean-গুলোর distribution প্রায় normal (bell-shaped) হয়। সাধারণ নিয়ম n ≥ 30, তবে খুব skewed population-এ আরও বড় sample লাগে। ৩০ সংখ্যাটিকে শুরুর বিন্দু হিসেবে ধরুন, কঠোর আইন হিসেবে নয়।
:::

:::formula The 95% band
$$ \mu \pm 1.96 \, SE $$
- $\mu$: population mean, the centre of the sampling distribution
- $1.96$: the normal-curve multiplier that captures the middle 95%
- $SE$: standard error, $\sigma/\sqrt{n}$
Read aloud: about 95% of sample means fall within 1.96 standard errors of the population mean.
:::

With $\sigma = 12$ and $n = 36$ (SE = 2), about 95% of sample means land within
$1.96 \times 2 = 3.92$ of $\mu$ [[S1 p.4-5]]. That is the seed of the confidence interval.

:::tr
**৯৫% ব্যান্ড:** σ = 12 এবং n = 36 হলে SE = 2, তাই প্রায় ৯৫% sample mean μ থেকে 1.96 × 2 = 3.92-এর মধ্যে থাকে। এখান থেকেই confidence interval-এর ধারণা আসে।
:::

:::panels Three numbers students mix up
#### Standard deviation (SD)
Spread of **individual values** in the data. Does not shrink as you collect more data.
+++
#### Standard error (SE)
Spread of **sample means** across samples: $\sigma/\sqrt{n}$. Shrinks as $n$ grows [[S1 p.4]].
+++
#### Bias
A **systematic** miss from how you sampled. A bigger $n$ does not shrink it [[S1 p.6]].
:::

:::contrast Standard deviation | Standard error
The standard deviation describes how spread out **individual values** are in the data.
+++
The standard error describes how spread out **sample means** are from sample to sample. It shrinks as $n$ grows; the SD does not [[S1 p.6]].
:::

:::pitfall A bigger sample does not remove bias
A larger sample reduces random error only [[S1 p.6]]. If the way you sample is skewed (only
asking students in the library), a bigger sample gives a more precise estimate of the wrong
number.
:::

:::quiz
Q: A survey asks 10,000 people who chose to click an online link. Compared with 500 random people, the big survey is
- [ ] more trustworthy, because its SE is much smaller
- [x] more precise but possibly biased, because size does not fix how people were selected
- [ ] unbiased, because the central limit theorem applies
Why: Large $n$ shrinks random error, not bias [[S1 p.6]]. The first option confuses precision with accuracy; the third misreads the CLT, which is about shape, not bias.
:::

:::cards Chapter 2 flashcards
Standard error :: the SD of the sampling distribution of x̄: σ/√n
Quadruple n :: halves the standard error
Central limit theorem :: for large n, x̄ is approximately normal whatever the population's shape
95% band :: about 95% of sample means lie within 1.96 SE of μ
SE vs SD :: SD = spread of individuals; SE = spread of sample means
:::
