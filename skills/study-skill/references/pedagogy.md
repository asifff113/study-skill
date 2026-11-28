# Pedagogy

How to explain so a student understands, remembers and can use the material. These rules
come from what the best study and teaching skills converged on, and from learning research
(practice testing and spaced practice work best; rereading and highlighting are weak;
Dunlosky et al., 2013).

## Contents
- Voice and calibration
- The learning path through a chapter
- The concept section, step by step
- Equations, derivations, algorithms
- Worked examples
- Misconceptions and boundaries
- Questions that teach
- Subject adaptations
- What to avoid

## Voice and calibration

- Write to "you", in plain words first, technical words second. Introduce every abbreviation
  with its full form the first time: "NFA (non-deterministic finite automaton)".
- Calibrate to the stated level. Intro or weak background: concrete analogies before
  notation, every calculation traced step by step, a Chapter 0 for prerequisites the course
  assumes. Undergraduate: intuition plus exact terms, formula contracts, realistic exam traps.
  Advanced: trade-offs, edge cases, "what changes if X?".
- Concrete before abstract: a small example or a familiar experience, then the general rule.
- Sentences short enough to follow on first read; vary their length so the text does not
  drone. Do not compress meaning to shorten sentences: split a hard sentence into two.
- Never list facts without the reason they are true. "What" plus "why" is the unit.
- No filler, no hype, no "In this section we will". Open each section on substance.

## The learning path through a chapter

1. **Orientation**: what this chapter answers, and how it connects to the previous one.
2. **The mental model**: one way of thinking that the rest of the chapter refines. Only if
   the topic honestly has one; a forced metaphor is worse than none.
3. **Concepts in dependency order**: each section assumes only what earlier ones taught.
   Map dependencies in `plan.md` first. The source's order is the default; reorder only
   when a dependency demands it, and say so.
4. **Synthesis**: how the pieces fit, a comparison table of easily confused ideas.
5. **Practice**: a `:::check` or `:::quiz` per section, `:::cards` per chapter, an
   `:::exam` box where the course is examined.

## The concept section, step by step

1. **Why it matters.** Open on the problem it solves or a puzzle the reader can feel. Name
   the concept after the reader has seen the need for it.
2. **Plain statement, then formal statement, then read aloud.** The precise definition in a
   `:::definition`, then a sentence that says it in everyday words. Every symbol and term is
   defined where it first appears, not in a glossary pages away.
3. **Mechanism.** How and why it works: the cause, the derivation, the argument. Justify every
   step a student might not see.
4. **Worked example.** See below. Use the source's own examples and numbers first.
5. **The common mistake.** The wrong belief students actually hold, why it is tempting, and
   the correct reasoning. Then the boundaries: when the idea does not apply, what it assumes.
6. **Connections.** What it relates to, what it is often confused with, what it is not.
7. **Retrieval.** Questions that make the reader produce the idea.

Every key idea appears in at least two forms: words plus a picture, a formula, a table or a
worked case. Different representations of the same idea use the same names and symbols.

## Equations, derivations, algorithms

- **No black-box formulas.** Every equation a student must use gets a `:::formula`: each
  symbol with meaning and unit, the formula read aloud, when it applies, what it assumes,
  and (in a deep dive if long) where it comes from.
- **Derivations**: numbered steps (`:::steps`), one move per step, a `Why:` line for each
  non-obvious move ("allowed because the terms are independent"). Never "it can be shown".
- **Algorithms**: the idea in one paragraph, the pseudocode, then a trace on a small input
  showing the state after every step (a table with one row per step works well).
- **Proofs**: state what is being proved and the strategy before the first line. Long
  proofs go in `:::proof`, but the statement and the idea of the proof stay in the body.
- Units on every number. Check that numbers in your examples actually satisfy the formula.

## Worked examples

- Input → each intermediate state → result. Show the arithmetic; do not jump.
- Say why each step is taken, not only what is done.
- Prefer the source's examples, cited. Add your own in `:::extra` or label it as yours.
- Then a variation: change one thing and show what changes in the answer.
- For exam courses, at least one example in the form the exam uses.
- Fade support across a chapter: early examples fully worked, later ones partially worked
  with the remaining steps as a `:::check`.

## Misconceptions and boundaries

- Name the specific wrong idea ("a bigger sample removes bias"), not a vague warning.
- Explain why it is tempting; then why it fails, with a case that breaks it.
- Use `:::contrast` for "mistake vs correct" pairs and a table for easily confused pairs
  (mitosis vs meiosis, type I vs type II error).
- State conditions explicitly: assumptions, domains, units, exceptions the source mentions.

## Questions that teach

- **Recall over recognition.** Prefer open `:::check` questions ("Explain why...", "What
  happens if...", "Compute...") to multiple choice. Use `:::quiz` for discrimination
  between close options.
- **Mix levels**: recall (define, state), comprehension (explain, compare), application
  (compute, predict, apply to a new case). Rough mix for undergraduates: 30/40/30.
- **Distractors are real mistakes.** Each wrong option is what a specific wrong model
  produces, so a miss tells the student which paragraph to reread. Explain both the right
  answer and the most tempting wrong one in `Why:`.
- Vary which option is correct. Avoid "all of the above", negatives in the stem, and
  options that differ only in length.
- **Answers teach**: an answer is a short worked explanation with a citation, not "B".
- Cards: one idea per card, the front is a question or cue, the back is the full answer.
- Spread practice: questions at the end of every section, a mixed set at the end of the
  chapter that revisits earlier chapters (interleaving).

## Subject adaptations

| Subject shape | Emphasise |
|---|---|
| Math, physics, engineering | formula anatomy, derivation steppers, worked numeric examples, units, graphs of how output changes with input |
| Computer science | algorithm traces, invariants, complexity with the reason, code with expected output, state diagrams |
| Biology, chemistry, medicine | processes as sequences, structure-function links, comparison tables, labelled diagrams redrawn from the source, numbers with units |
| Law, policy | rule → elements → exceptions → application to facts; case comparisons; decision trees |
| History, social science | causes and consequences, timelines on a true scale, competing interpretations kept apart, primary-source quotes short and exact |
| Languages | patterns in real sentences, annotated examples, production exercises that fade support |
| Exam prep from past papers | topics ranked by how often they recur, every past question solved in full, the course's own notation and conventions |

## What students say makes a guide feel worth studying

From guides students rated highly (exam prep from lecture slides, visual and bilingual):

- **Organise by the course's own modules**, each tagged with its slide range, so the student
  can map the guide onto the lecture ("Module 3 · Slides 19-26").
- **Open each chapter with its question** in one line (`:::tagline`).
- **Groups of related terms side by side** (`:::panels`): component, connector, style as
  three cards, each defined in one or two sentences, then the paragraph that relates them.
- **Colour means something and stays consistent**: each style, actor or category keeps one
  highlighter colour in the prose, its diagram nodes and its table cells.
- **Flag what the exam loves.** If the source stresses a table or a distinction ("memorise
  this 2x2 matrix"), say so in an `:::exam` box and reproduce the table in full.
- **Let them play with the mechanism**: switch between variants of a diagram (`:::tabs`),
  step a request through the system, press a button that crashes a pod and watch it heal.
- **Bilingual on request**: an explanation in the student's first language under each
  English paragraph, technical terms kept in English as they appear in exams.
- **A scored quiz at the end** with explanations for every option, covering every chapter.

## What to avoid

- Definition-first openings with no reason to care; glossaries up front.
- Walls of prose with no example, no structure and no question for pages.
- "Summary" sections that repeat headings instead of synthesising.
- Single representation only (only prose, or only a diagram).
- Analogies without saying where they stop working.
- Stacked headings and empty ledes before the point.
- Praise or filler in answers ("Great question!").
- Inventing numbers, quotes, page references or "typical" values.
