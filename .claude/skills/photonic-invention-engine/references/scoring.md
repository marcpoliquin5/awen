# Scoring and cutting ideas

## Heilmeier Catechism (DARPA's 8 questions, darpa.mil/about/heilmeier-catechism)
1. What are you trying to do? Articulate your objectives using absolutely no jargon.
2. How is it done today, and what are the limits of current practice?
3. What is new in your approach and why do you think it will be successful?
4. Who cares? If you are successful, what difference will it make?
5. What are the risks?
6. How much will it cost?
7. How long will it take?
8. What are the mid-term and final "exams" to check for success?

For each idea, mark which questions you can already answer with evidence and which are open. Questions 2-3
require the prior-art pass; question 8 is the decisive experiment.

## Likelihood x impact (Fischbach & Walsh, Cell 187, 1828, 2024)
Plot ideas on likelihood of success vs impact if successful; work to move them right (de-risk) and up (enlarge).
Useful habits from the paper: fix one parameter and let others float (e.g. fix the workload, vary the
architecture); plan decision points in advance; when stuck, invert the problem.

## Rubric (1-5 each; write one line of justification per score)

| Criterion | 1 | 5 |
| --- | --- | --- |
| Impact on dominant term | minor term or <2x | dominant term, >=10x estimated with sourced inputs |
| Likelihood | needs unproven physics | known physics, engineering risk only |
| Evidence reachable in 2 weeks | nothing testable | L1 result in awen with an existing driver |
| Novelty (after search) | well known and exploited | apparently new, searched arXiv + patents |
| Space leverage | none | removes continuous power or radiation-sensitive parts |
| Venture / IP value | none | clear buyer or partner; patentable or defensible know-how |

Report likelihood x impact as the headline; use the rest to break ties and to explain.

## Mapping evidence levels to readiness
| AWEN level | Meaning | Roughly NASA TRL |
| --- | --- | --- |
| L0 | math reference | 1-2 |
| L1 | simulated with a physics/noise model | 2-3 |
| L2 | hardware-lowerable commands, no device | 3-4 (software) |
| L3 | measured on hardware | 4+ (component/breadboard) |
Do not claim a TRL above what the evidence shows; say "TRL 2-3 (simulation)" rather than rounding up.

## Kill criteria (write them before testing)
- The idea's target term is not dominant at any realistic operating point (calculator shows < 10% share).
- It needs a value that cannot be sourced and cannot be bounded by a published envelope.
- Prior art already demonstrates it and AWEN adds nothing specific (unless integrating it is the value).
- The decisive experiment fails its pre-stated threshold.
- It conflicts with a killed result without explaining what is different.

## Idea card fields
See the output format in SKILL.md. Every card ends with the decisive experiment and the Heilmeier gaps.
