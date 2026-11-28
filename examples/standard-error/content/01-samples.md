# Samples and their statistics {tag="Chapter 1 · Slides 2-3"}

:::tagline
"One sample is one draw from a whole pile of possible answers."
:::

Before you can say how wrong a sample might be, you need words for the two things being
compared: the group you care about and the part of it you actually measured. This chapter
sets up that vocabulary and then asks what happens when the measurement is repeated.

## Population, sample, parameter, statistic {#population-sample}

:::intuition Why the vocabulary matters
Suppose you want the average sleep of every student at your university. You cannot ask all
of them, so you ask 50. The average of those 50 is a fact about your 50 students. What you
actually want is a fact about everyone. Statistics is the craft of getting from the first
kind of fact to the second, and of saying how far off you might be.
:::

The lecture names four ideas that keep these two worlds apart [[S1 p.2]]:

| Term | What it is | Example | Symbol |
|---|---|---|---|
| **Population** | the whole group you want to learn about | every student at the university | |
| **Sample** | the part of the population you actually measure | the 50 students you asked | $n$ = sample size |
| **Parameter** | a number that describes the population | the mean sleep of all students | $\mu$ (population mean) |
| **Statistic** | a number computed from a sample | the mean sleep of your 50 | $\bar{x}$ (sample mean) |

:::definition Parameter and statistic
A **parameter** is a number that describes the population, such as the population mean $\mu$.
A **statistic** is a number computed from a sample, such as the sample mean $\bar{x}$. We use
the statistic to estimate the parameter [[S1 p.2]].
:::

In words: the [parameter]{.yellow} is the true answer you want; the [statistic]{.blue} is your
best guess at it from the data you have. A useful memory hook is that **p**arameter goes with
**p**opulation and **s**tatistic goes with **s**ample.

:::tr
**প্যারামিটার ও স্ট্যাটিস্টিক:** প্যারামিটার হলো পুরো population-এর আসল মান (যেমন μ), যা আমরা জানতে চাই কিন্তু সাধারণত জানি না। স্ট্যাটিস্টিক হলো আমাদের sample থেকে হিসাব করা মান (যেমন x̄), যা দিয়ে আমরা প্যারামিটার অনুমান করি। মনে রাখার কৌশল: **P**arameter → **P**opulation, **S**tatistic → **S**ample।
:::

The parameter is fixed. There is one true mean sleep for the whole university at a given
time, even though nobody knows it. The statistic is not fixed: ask a different 50 students
and you will get a different $\bar{x}$. The lecture calls this **sampling variability**:
different samples give different values of the statistic [[S1 p.2]]. Sampling variability is
not a mistake anyone made. It happens even when every sample is drawn perfectly at random and
every answer is recorded perfectly, simply because each sample contains different people.

:::tr
**Sampling variability (স্যাম্পলিং ভ্যারিয়েবিলিটি):** প্যারামিটার স্থির থাকে, কিন্তু প্রতিটি নতুন sample-এ ভিন্ন মানুষ থাকে বলে স্ট্যাটিস্টিকের মান প্রতিবার একটু আলাদা হয়। এটা কোনো ভুল নয়; নিখুঁতভাবে random sample নিলেও এটা ঘটে।
:::

:::contrast
"My sample mean was 6.8 hours, so the average student sleeps 6.8 hours."
+++
Your *sample* averaged 6.8 hours. The population mean $\mu$ is unknown; 6.8 is an estimate of
it, and another random sample would give a somewhat different estimate.
:::

:::check
Q: A pollster asks 1,000 voters and finds 52% support a policy. Name the population, the sample, the parameter and the statistic.
A: Population: all voters. Sample: the 1,000 voters asked. Parameter: the true share of all voters who support the policy (unknown). Statistic: 52%, the share in the sample, used to estimate the parameter [[S1 p.2]].
Q: Why would a second, equally careful poll of 1,000 voters probably not give exactly 52%?
A: Because of sampling variability: the second poll contains different people, so its statistic differs even though nothing went wrong [[S1 p.2]].
:::

## The sampling distribution {#sampling-distribution}

:::intuition A thought experiment
Your one sample gave one $\bar{x}$. Now imagine a thousand classmates each drawing their own
random sample of the same size and computing their own $\bar{x}$. If you plotted all those
means, what shape would the pile make, where would it sit, and how wide would it be? That
pile is what the rest of the lecture is about.
:::

:::definition Sampling distribution of the sample mean
Draw every possible sample of size $n$ from the population and compute $\bar{x}$ for each one.
The distribution of those values is the **sampling distribution** of the sample mean [[S1 p.3]].
:::

In words: it is the distribution of the answers you *could* have got. You never see it
directly, because you only ever draw one sample, but it tells you how much to trust the one
answer you have.

**Its centre is the truth.** The mean of all those sample means equals the population mean:
the mean of $\bar{x}$ is $\mu$ [[S1 p.3]]. Because of this, $\bar{x}$ is called an
[unbiased estimator]{.green} of $\mu$: it does not systematically aim too high or too low. Any one
sample can miss, in either direction, but the misses cancel out on average.

:::tr
**Unbiased estimator:** সব সম্ভাব্য sample mean-এর গড় ঠিক population mean μ-এর সমান। তাই x̄ গড়ে বেশি বা কম দিকে ঝুঁকে থাকে না। একটি sample ভুল করতে পারে, কিন্তু অনেক sample-এর ভুলগুলো গড়ে কাটাকাটি হয়ে যায়।
:::

:::chain From one sample to the whole pile
Population :: fixed μ, unknown
Sample :: n values drawn at random
Statistic :: x̄ from this sample
Repeat :: many samples, many x̄
Sampling distribution :: centred on μ
:::

:::formula The centre of the sampling distribution
$$ E(\bar{x}) = \mu $$
- $E(\bar{x})$: the mean of the sampling distribution, the average of $\bar{x}$ over all possible samples
- $\mu$: the population mean
Read aloud: the expected value of the sample mean is the population mean.
:::

:::example Averages of dice
A single fair die shows 1 to 6 with equal chance, so its population mean is
$\mu = (1+2+3+4+5+6)/6 = 3.5$ [[S1 p.3]].

1. **Samples of size 1.** Each "sample mean" is just one roll, so it can be anything from 1 to
   6, each equally likely. The values are spread evenly across the whole range.
2. **Samples of size 2.** Roll two dice and average them. There are $6 \times 6 = 36$ equally
   likely pairs. Only one pair gives a mean of 1 (both ones) and only one gives 6, but six pairs
   give 3.5: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1).
3. **What changed and what did not.** The averages of two dice still centre on 3.5, but they
   bunch closer to it than single rolls do [[S1 p.3]]. The centre stayed at $\mu$; the spread
   got smaller.
:::

That last observation is the bridge to Chapter 2. Averaging does not move the centre of the
sampling distribution; it narrows it. How fast it narrows is exactly what the standard error
measures.

:::pitfall Unbiased does not mean accurate
An unbiased estimator is right *on average across many samples*. Your single sample can still
be far from $\mu$. "Unbiased" describes where the sampling distribution is centred, not how
close any one result is.
:::

:::check
Q: In your own words, what is the sampling distribution of $\bar{x}$, and why can you never observe it directly?
A: It is the distribution of the sample means you would get from all possible samples of size $n$. You only ever draw one sample, so you see one value from it, never the whole distribution [[S1 p.3]].
Q: What does it mean that $\bar{x}$ is an unbiased estimator of $\mu$?
A: The mean of its sampling distribution equals $\mu$, so it neither overestimates nor underestimates on average, even though individual samples miss [[S1 p.3]].
:::

:::quiz
Q: You average 2 dice many times and plot the averages. Compared with single rolls, the averages are
- [ ] centred higher than 3.5, because there are more dice
- [x] centred at 3.5, but bunched more tightly around it
- [ ] spread evenly from 1 to 6, like single rolls
Why: Averaging leaves the centre at $\mu = 3.5$ and shrinks the spread [[S1 p.3]]. The first option confuses the size of the sample with its centre; the third describes samples of size 1.
:::

:::cards Chapter 1 flashcards
Population :: the whole group you want to learn about
Sample :: the part of the population you actually measure
Parameter :: a number describing the population, such as the population mean μ
Statistic :: a number computed from a sample, such as the sample mean x̄, used to estimate a parameter
Sampling variability :: different samples give different values of the same statistic
Sampling distribution :: the distribution of a statistic over all possible samples of size n
Unbiased estimator :: a statistic whose sampling distribution is centred on the parameter
:::
