<!-- Slide number: 1 -->
FLORIDA POLYTECHNIC UNIVERSITY · CEN5728 ADVANCED HCI · FALL 2026 · GROUP 4
# Do People Trust AI More When It Explains Itself?
A comparative study of explanation interfaces for AI fact-check labels
Afzal Hossain Sohag · Bibek Gupta · Deepthi Reddy Chelladi
Md Shamimul Islam · Mohamed Sylla · Siwani Sah

### Notes:
Speaker 1 (about 15 s). Introduce the group and the title. “We are Group 4. Our project asks whether people trust an AI more when it explains itself, and whether that trust is deserved.” Talk plan: about 13 minutes, then questions.

<!-- Slide number: 2 -->
INTRODUCTION
@AlderLakeWatch
verified
![Verified](Google Shape;33;p5)
# Would you believe this label?
Lake Alder “hit a record low.”
You have a few seconds.
AI label:
Likely accurate
![Check](Google Shape;38;p5)
Agree, or disagree?
Fictional example from our study
Group 4 · CEN5728 Advanced HCI
2

### Notes:
Speaker 1 (about 20 s). Ask the class for a show of hands: who agrees with this label, who disagrees? Wait a moment, then advance.

<!-- Slide number: 3 -->
INTRODUCTION
# The label was wrong
THE OFFICIAL (FICTIONAL) RECORD
@AlderLakeWatch
verified
![Verified](Google Shape;52;p6)
Lowest since 2019
Lake Alder “hit a record low.”
The record low was set in 2012, so this was not a record.
WRONG
AI label:
Likely accurate
![Check](Google Shape;57;p6)
An AI labeler will sometimes be wrong. Does explaining itself help people notice?
Group 4 · CEN5728 Advanced HCI
3

### Notes:
Speaker 1 (about 20 s). The fact sheet shows the record low was in 2012, so the post is misleading and the AI label was wrong. This is exactly the situation our study is about: an AI labeler that is sometimes wrong, and people who have seconds to decide.

<!-- Slide number: 4 -->
INTRODUCTION · PURPOSE OF THE STUDY
# The goal is appropriate reliance, not more trust
AI label is right
AI label is wrong
Platforms tag posts “likely accurate” or “likely misleading,” and explanations are the usual remedy [11, 27].
Appropriate
Over-reliance
You agree
Trust that rises without better error detection leaves people more exposed when the AI fails [24, 32].
The dangerous case
Under-reliance
Appropriate
RESEARCH QUESTION
You disagree
Does the way an AI fact-check label explains itself change how appropriately people rely on it?
Group 4 · CEN5728 Advanced HCI
4

### Notes:
Speaker 1 (about 35 s). Why we did this study. Explanations are usually added to make people trust AI more. But more trust is not the goal. We want appropriate reliance: agree when the AI is right, disagree when it is wrong [24, 32]. The orange cell, agreeing with a wrong label, is the dangerous one. So our research question is whether the way the label explains itself changes how appropriately people rely on it.

<!-- Slide number: 5 -->
INTRODUCTION · HYPOTHESES
# Research questions and hypotheses

| Research question | Hypothesis tested (α = .05) |
| --- | --- |
| RQ1 (primary): Does the interface change appropriate reliance? | H1: Reliance differs between interfaces and is highest in C |
| RQ2: Does it change how often people catch wrong labels? | H2: Rejection differs and is lower in B and D than in C |
| RQ2: Can people catch wrong labels at all? | H3: Detection is better than chance (π > .5) |
| RQ3: Does it change self-reported trust? | H4: Trust is higher with an explanation (B, C, D) than without (A) |
| RQ4: Does it change perceived fairness? | H5: Fairness is higher with an explanation than without |

Null hypotheses: no difference across interfaces (H1, H2, H4, H5); detection no better than chance (H3). Exploratory, with no hypothesis: tension, frustration, confidence, decision time, evidence use and preference.
Group 4 · CEN5728 Advanced HCI
5

### Notes:
Speaker 1 (about 35 s). Four research questions and five hypotheses. RQ1 is the primary one. We predicted the interactive Why? panel, interface C, would give the best reliance, because it puts the claim next to the record, which makes checking cheap [37]. H3 is different: it tests whether people can catch wrong labels better than chance at all. The others compare interfaces. Each has a null hypothesis, tested at alpha .05.

<!-- Slide number: 6 -->
BACKGROUND
# Prior work disagrees on whether explanations help
THEY CAN MISLEAD
THEY CAN HELP
They raise acceptance whether the AI is right or wrong [1, 13]
A meaningless reason persuades almost as well as a real one [23]
More transparency can hide large mistakes [31]
People already over-rely on automation [28, 29, 34]
When they make the AI’s answer cheap to check [14, 37, 41]
Forcing people to think reduces over-reliance, but is liked less [3]
“Why” and “why not” explanations aid understanding [26]
Interactive explanations aid comprehension but take time [6]
Formats we compare: a static reason, an interactive panel with progressive disclosure [36], and a counterfactual “what would change the label” [38].
Group 4 · CEN5728 Advanced HCI
6

### Notes:
Speaker 2 (about 40 s). The background. Prior work points both ways. On one side, explanations can increase acceptance whether or not the AI is right [1, 13], and even a meaningless reason can persuade [23]. On the other, explanations help when they make the answer cheap to verify [14, 37]. We compare three common formats from this literature: static, interactive and counterfactual.

<!-- Slide number: 7 -->
CHALLENGES
# Challenges, and the gap we address
Trust is not behavior
Labels have side effects
Fairness depends on style
Errors must be checkable
Self-reported trust and actual reliance often differ [35], so both must be measured.
Unlabeled false posts can seem more accurate; general warnings lower belief in true ones [7, 30].
The style of an explanation shapes how fair an automated decision seems [2, 10, 33].
Measuring error detection needs AI outputs that are wrong in ways people can verify [34].
RESEARCH GAP
Few studies compare static, interactive and counterfactual explanations on the same task, with verifiable wrong outputs, while also measuring trust, fairness and preference.
Group 4 · CEN5728 Advanced HCI
7

### Notes:
Speaker 2 (about 40 s). Four challenges shaped our design. First, what people say about trust differs from what they do, so we measured both. Second, labels have side effects of their own. Third, explanation style changes perceived fairness, so we measured fairness too. Fourth, to test error detection, the AI must be wrong in ways people can check. That leads to the gap: few studies compare these three formats on the same task with verifiable errors.

<!-- Slide number: 8 -->
BACKGROUND · CONTRIBUTIONS
# What this study adds
1
2
3
An open-source study application
A controlled comparison
Behavioral evidence
Static, interactive and counterfactual explanations against a label-only baseline, with planted errors people could verify.
No interface improved appropriate reliance. The preferred interface was not the one that helped, and opening the source went with catching errors.
Scripted AI labels in four interfaces. Correct answers stay on the server. Logs decisions, confidence, timing and evidence use.
Group 4 · CEN5728 Advanced HCI
8

### Notes:
Speaker 2 (about 25 s). Our three contributions: a working, open-source study app; a controlled comparison of four interfaces with planted errors; and behavioral evidence about what does and does not help. Now my teammate will walk you through the method.

<!-- Slide number: 9 -->
METHODOLOGY · THE PROTOTYPE
# Four interfaces; only the explanation changes
![Screenshots of the four trial screens of our web app: A label only with an empty explanation box, B one static reason, C an opened Why? panel with Source, Claim vs record and Wording rows, and D a counterfactual sentence.](Google Shape;171;p12)
Screenshots from our deployed web app. Every interface also offered an optional Fact sheet with the official record, and Agree / Disagree buttons.
Group 4 · CEN5728 Advanced HCI · Live app: trustable-ai.vercel.app
9

### Notes:
Speaker 3 (about 40 s). These are real screenshots of our prototype. Each trial shows a fictional post, the AI label and an explanation area. Only the explanation area changes. A shows nothing. B shows one fixed sentence. C has a Why? button that opens three rows: Source, Claim versus record, and Wording. D gives one counterfactual sentence saying what would change the label. A Fact sheet button with the official record was available in all four. If time allows, open the live demo at trustable-ai.vercel.app.

<!-- Slide number: 10 -->
METHODOLOGY · MATERIALS AND PROGRAMS
# We planted the errors so we could measure them
MATERIALS
APPLICATION
24 fictional posts about two made-up places, Riverton and Alder County, so outside knowledge cannot help
Environment, public services and local events; four sets of six
Verified badges and sensational wording balanced, so they are not reliable cues
Every post has a fact sheet, a static reason, three Why? rows and a counterfactual, written in advance
React 18 + TypeScript front end; Express 5 + SQLite back end
Scripted labels, no real AI model (Wizard-of-Oz [9])
Correct answers stay on the server
Participation code never stored, only a salted hash
Auto-save and resume; admin CSV / JSON export
Group 4 · CEN5728 Advanced HCI
10

### Notes:
Speaker 3 (about 40 s). The materials and the program. We wrote 24 fictional posts about two made-up places, so no one could use outside knowledge. Badges and dramatic wording were balanced, so only the fact sheet reliably showed the truth. The app is React and TypeScript with an Express and SQLite back end. It is a Wizard-of-Oz design [9]: no real AI runs, so we decide exactly which labels are wrong, and every participant gets a fair, repeatable test.

<!-- Slide number: 11 -->
METHODOLOGY · PARTICIPANTS AND DESIGN
# Nineteen participants used all four interfaces
19
WITHIN-SUBJECTS DESIGN [5]
4 interfaces × 2 posts (1 correct label, 1 wrong) = 152 trials
participants, convenience sample

| Order | Part 1 | Part 2 | Part 3 | Part 4 | n |
| --- | --- | --- | --- | --- | --- |
| 1 | A | B | D | C | 5 |
| 2 | B | C | A | D | 5 |
| 3 | C | D | B | A | 5 |
| 4 | D | A | C | B | 4 |

Recruited by link and QR code: campus groups, other classes, notice boards, friends and family
Adults (18+) who read English
Age 25–34: 14 · 18–24: 3 · 35–44: 2
13 men, 5 women, 1 no answer; 17 with a graduate degree
Excluded: pilots, 3 abandoned, 1 in progress
Williams Latin square [39] balances order. Each person saw two false alarms and two misses.
Group 4 · CEN5728 Advanced HCI
11

### Notes:
Speaker 3 (about 40 s). Nineteen adults completed the study, recruited by link and QR code. The sample was young and highly educated, which we return to in the limitations. Each person used all four interfaces, two posts each: one with a correct label and one with a wrong label, so the AI was right half the time in every condition. A within-subjects design suits a small sample [5]. We counterbalanced the order with a Williams Latin square [39], so each interface appears once in each position.

<!-- Slide number: 12 -->
METHODOLOGY · PROCEDURE
# Each session followed the same five steps
STEP 1
STEP 2
STEP 3
STEP 4
STEP 5
Consent and code
Instructions
Four parts
Final survey
Debrief
One unscored practice post
One per interface: two posts, then a questionnaire
Background and preferred part
Scripted AI, planted errors and real facts revealed
![arrow-right](Google Shape;218;p15)
![arrow-right](Google Shape;223;p15)
![arrow-right](Google Shape;228;p15)
![arrow-right](Google Shape;233;p15)
Electronic consent; code kept only as a hash
ON EVERY TRIAL
AFTER EACH PART
Read the post → AI label appears after 800 ms → optionally open the Fact sheet (and Why? in C) → Agree or Disagree → rate confidence 1–7
12 trust items [19] · 2 fairness items · tension · NASA-TLX frustration slider, 0–100 [16]
Remote and self-paced on the participant’s own device · one-second Undo · median 15.8 min (range 3.9–70.0) · 3–9 November 2026
Group 4 · CEN5728 Advanced HCI
12

### Notes:
Speaker 4 (about 40 s). Every session followed the same five steps: consent, instructions with a practice post, four parts with one interface each, a final questionnaire, and a debrief that revealed the planted errors. On every trial, people read the post, could open the fact sheet, chose Agree or Disagree, and rated their confidence. After each part they rated trust, fairness, tension and frustration. Sessions were remote and took a median of 15.8 minutes.

<!-- Slide number: 13 -->
METHODOLOGY · MEASURES AND ANALYSIS
# What we measured, and how we tested it

| Measure (per participant and interface) | Scale |
| --- | --- |
| Appropriate reliance (primary) | 0, .5, 1 |
| Wrong-label rejection | 0 / 1 |
| Correct-label acceptance | 0 / 1 |
| Trust, 12 items [19] | 1–7 |
| Perceived fairness, 2 items | 1–7 |
| Tension; confidence | 1–7 |
| Frustration, NASA-TLX item [16] | 0–100 |
| Decision time | seconds |

STATISTICAL TESTS
Friedman test [15] with Kendall’s W
Cochran’s Q [8] for yes/no outcomes
Repeated-measures ANOVA as a parametric check
Wilcoxon signed-rank, Holm-corrected [18]
Logistic GEE for detection vs. chance, clustered by participant
Non-parametric tests are primary: each person made only two decisions per interface.
Group 4 · CEN5728 Advanced HCI
13

### Notes:
Speaker 4 (about 35 s). Our primary measure is appropriate reliance: the share of the two posts decided correctly, meaning agreeing with the correct label and rejecting the wrong one. We also measured self-reported trust with the Jian et al. scale [19], fairness, tension and frustration. Because each person gave only two decisions per interface, our main tests are non-parametric: Friedman and Cochran’s Q, with a GEE model for the test against chance. All analyses were scripted on the exported data.

<!-- Slide number: 14 -->
RESULTS · H1 AND H2
# No interface measurably improved reliance
H1 · Appropriate reliance
![Three bar charts by interface. Appropriate reliance is between .55 and .66 for all four. Wrong-label rejection is 11, 7, 6 and 11 of 19 for A to D. Correct-label acceptance is 12, 18, 15 and 14 of 19.](Google Shape;269;p17)
Friedman χ²(3) = 1.11, p = .775, W = .019
Fail to reject H0
H2 · Wrong-label rejection
Cochran’s Q(3) = 5.30, p = .151
Fail to reject H0
C, predicted best, was lowest.
Means with 95% bootstrap CIs; dashed line = chance (.5). Error type overlapped with interface in this sample.
Group 4 · CEN5728 Advanced HCI
14

### Notes:
Speaker 4 (about 45 s). Our first result. Appropriate reliance was similar for all four interfaces, between .55 and .66. The Friedman test was not significant, p = .775, so we fail to reject the null for H1. Against our prediction, C was descriptively the lowest; the Why? panel was optional and opened on only 20 of 38 trials. For H2, wrong-label rejection ranged from 6 of 19 in C to 11 of 19 in A and D, also not significant, p = .151. Caveat: A and C mostly carried false alarms and B and D mostly misses, so error type overlaps with interface.

<!-- Slide number: 15 -->
RESULTS · H3
# Most wrong labels were followed, not caught
46%
![Slope chart linking each participant’s agreement with correct labels to their agreement with wrong labels. Mean agreement drops from .78 to .54.](Google Shape;304;p18)
35 of 76 wrong labels rejected
Estimated rejection probability with 95% CI
chance .50
![ellipse](Google Shape;295;p18)
.33
.60
H3 · Detection vs. chance
GEE z = −0.56, one-sided p = .712. The CI reaches .60, so a modest ability is not ruled out.
Fail to reject H0
Agreement: 78% with correct labels vs. 54% with wrong ones (Wilcoxon p = .052, r = .45)
Group 4 · CEN5728 Advanced HCI
15

### Notes:
Speaker 5 (about 40 s). Pooled across all interfaces, people rejected only 35 of 76 wrong labels, 46 percent. The GEE model gives a confidence interval from .33 to .60, which includes chance, so we fail to reject the null for H3: no evidence that people caught errors better than chance. On the right, each line is one participant. They agreed with correct labels 78 percent of the time and with wrong labels 54 percent of the time. That gap just missed significance. In other words, people followed more than half of the wrong labels: the over-reliance pattern described in the literature [24, 29].

<!-- Slide number: 16 -->
RESULTS · H4 AND H5
# Trust and fairness barely moved
![Half-violin plots of trust and perceived fairness by interface. Mean trust is between 3.97 and 4.25 for all four interfaces. Mean fairness is between 4.47 and 4.82, lowest for C.](Google Shape;316;p19)
H4 · Trust (1–7)
Friedman χ²(3) = 1.12, p = .772
Fail to reject H0
H5 · Fairness (1–7)
Friedman χ²(3) = 3.88, p = .275
Fail to reject H0
Trust scale reliable: Cronbach’s α = .85
Exploratory: tension, frustration, confidence and decision time did not differ either (all p ≥ .21).
Group 4 · CEN5728 Advanced HCI
16

### Notes:
Speaker 5 (about 35 s). Trust was moderate everywhere, from 3.97 to 4.25 out of 7, not significant, so H4 is not supported. The trust scale was reliable, alpha .85, so this is unlikely to be a measurement problem. All three explanation interfaces were rated slightly more trustworthy than A, the direction earlier studies predict [12, 13], but the difference was tiny, as Cheng et al. also found [6]. Fairness was not higher with explanations either: label-only tied for the highest. H5 is not supported.

<!-- Slide number: 17 -->
RESULTS · PREFERENCE (EXPLORATORY)
# People preferred C, but it did not help them
PREFERRED INTERFACE (18 WHO NAMED ONE)
APPROPRIATE RELIANCE (MEAN)
A Label only
.61
![Horizontal bar chart of preferred interface: C Interactive Why? 11, B Static reason 5, A Label only 1, D Counterfactual 1.](Google Shape;339;p20)
B Static reason
.66
C Why? (lowest)
.55
D Counterfactual
.66
No significant difference (p = .775)
11 of 19 chose C · exact multinomial p = .002
Preference is not performance.
Group 4 · CEN5728 Advanced HCI
17

### Notes:
Speaker 5 (about 35 s). Our clearest result. 11 of 19 people preferred the interactive Why? panel, a significant preference. Yet C had the lowest appropriate reliance of all four. Liking an interface is not the same as deciding better with it. Buçinca et al. found a similar gap: the designs that reduce over-reliance are not the ones people like most [3]. Only one participant wrote a comment, so our qualitative data come mainly from this preference question.

<!-- Slide number: 18 -->
RESULTS · USE OF EVIDENCE (EXPLORATORY)
# Checking the source went with catching errors
![Two bar charts of wrong-label rejection. Fact sheet opened 22 of 31 versus not opened 13 of 45. Why? panel opened 2 of 9 versus not opened 4 of 10.](Google Shape;375;p21)
71%
of wrong labels rejected when the fact sheet was opened (22 of 31)
29%
rejected when it was not opened (13 of 45)
Odds ratio 6.02 (Fisher p < .001); 6.10 when clustered by participant (GEE). Correlational: people chose whether to open it. The Why? panel showed no such link (2/9 vs. 4/10, p = .628).
Group 4 · CEN5728 Advanced HCI
18

### Notes:
Speaker 6 (about 40 s). Our strongest association. When people opened the fact sheet, they rejected 71 percent of wrong labels; when they did not, only 29 percent. The odds ratio is about 6, and it holds when we cluster by participant. Opening the Why? panel showed no such link. Important caveat: people chose whether to open the sheet, so this is correlational, not causal. More careful people may simply both check and reject more.

<!-- Slide number: 19 -->
RESULTS · SUMMARY OF HYPOTHESIS TESTS
# None of the five null hypotheses was rejected

|  | Measure | Test | Result | Decision |
| --- | --- | --- | --- | --- |
| H1 | Appropriate reliance | Friedman | χ²(3) = 1.11, p = .775 | Fail to reject |
| H2 | Wrong-label rejection | Cochran’s Q | Q(3) = 5.30, p = .151 | Fail to reject |
| H3 | Detection vs. chance | GEE, one-sided | z = −0.56, p = .712 | Fail to reject |
| H4 | Trust | Friedman | χ²(3) = 1.12, p = .772 | Fail to reject |
| H5 | Perceived fairness | Friedman | χ²(3) = 3.88, p = .275 | Fail to reject |

SIGNIFICANT, BUT EXPLORATORY
READING THE NULLS
Preference for C (p = .002) · fact-sheet use differed by interface (p = .038) · fact sheet linked to rejection (p < .001) · misses caught less often than false alarms (p = .035)
With 19 people, a Friedman test reaches p < .05 only when W ≥ .137. A non-significant result does not show the interfaces are equivalent.
Group 4 · CEN5728 Advanced HCI
19

### Notes:
Speaker 6 (about 30 s). In summary, none of our five pre-specified null hypotheses could be rejected. Four exploratory findings were significant, but they were not pre-registered or corrected for multiple tests, so they need confirming. And a null result is not proof of equivalence: with 19 people we could only detect moderate or large effects.

<!-- Slide number: 20 -->
CONCLUSION · DESIGN IMPLICATIONS
# What designers can take from this
![Search](Google Shape;403;p23)
![Warning](Google Shape;407;p23)
![Users](Google Shape;411;p23)
Bring the evidence to the user
Be careful with short, confident reasons
Test behavior, not just preference
Showing the record a claim can be checked against may help more than describing how the AI decided [14, 37].
The static reason drew the most agreement with both right and wrong labels, though not significantly [1, 13, 23].
Include wrong AI outputs: being liked or agreed with is not the same as helping [3, 20].
These are suggestions drawn from correlational and non-significant patterns, not proven causal effects.
Group 4 · CEN5728 Advanced HCI
20

### Notes:
Speaker 6 (about 35 s). Three takeaways for designers. First, bring the evidence to the user: the fact sheet, not the explanation, went with catching errors. Second, be careful with short confident reasons: the static reason drew the most agreement, right or wrong. Third, test with behavior and with wrong AI outputs, not just by asking people what they like.

<!-- Slide number: 21 -->
CONCLUSION · LIMITATIONS AND FUTURE WORK
# Limitations, and the next study for each

| Limitation | Future work |
| --- | --- |
| Small, young, highly educated, mostly male sample | Larger and more diverse samples |
| Error type confounded with interface | At least two full counterbalancing cycles (32 people) |
| C adds facts as well as interactivity | A static condition with the same facts as C |
| One wrong-label trial per interface | More wrong-label trials per interface |
| Fictional, low-stakes posts; AI wrong half the time; remote | Test evidence-first designs in more realistic use |
| Only one written comment | Ask participants why they prefer an interface |

Posts also differed across interfaces, and with 19 participants the set rotation balanced this only partly.
Group 4 · CEN5728 Advanced HCI
21

### Notes:
Speaker 6 (about 35 s). Our limitations, each paired with a next step. The sample was small and not diverse. Error type overlapped with interface because the second counterbalancing cycle had only three people; 32 participants would fix that. Interface C added facts as well as interactivity, so a static version with the same facts would separate the two. We had one wrong-label trial per interface, the posts were low-stakes, and our qualitative feedback was thin.

<!-- Slide number: 22 -->
CONCLUSION · BACK TO OUR QUESTION
Adding an explanation did not measurably change how much people trusted the AI, or how well they relied on it.
Participants followed more than half of the wrong labels. They liked the interactive panel best, but checking the source was what went with catching errors.
LOOKING AHEAD
Make the evidence easy to check, and test it with more people, two full counterbalancing cycles and more wrong-label trials per interface.
Group 4 · CEN5728 Advanced HCI
22

### Notes:
Speaker 6 (about 30 s). Back to our opening question: do people trust AI more when it explains itself? In our study, not measurably, and explanations did not help people catch wrong labels. People liked the interactive panel, but what went with catching errors was checking the source. Looking ahead, the more promising direction is to make evidence easy to check and to test it with more people and more errors. Thank you.

<!-- Slide number: 23 -->
GROUP 4 · CEN5728 ADVANCED HCI
# Thank you
Questions?
Live app: trustable-ai.vercel.app

### Notes:
All speakers. Leave this slide up during questions. Likely questions: Why fictional posts? (So outside knowledge cannot help.) Why Wizard-of-Oz? (So we control which labels are wrong.) Why non-parametric tests? (Only two decisions per interface.) Is the fact-sheet effect causal? (No, correlational: people chose to open it.) Why did the topic change from the proposal? (Answer as agreed in the group.)

<!-- Slide number: 24 -->
REFERENCES · ACM FORMAT
# References (1 of 6)
[1] Gagan Bansal, Tongshuang Wu, Joyce Zhou, Raymond Fok, Besmira Nushi, Ece Kamar, Marco Tulio Ribeiro, and Daniel Weld. 2021. Does the whole exceed its parts? The effect of AI explanations on complementary team performance. In Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems (CHI ’21). Association for Computing Machinery, New York, NY, USA, 1–16. doi:10.1145/3411764.3445717
[2] Reuben Binns, Max Van Kleek, Michael Veale, Ulrik Lyngs, Jun Zhao, and Nigel Shadbolt. 2018. ‘It’s reducing a human being to a percentage’: Perceptions of justice in algorithmic decisions. In Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems (CHI ’18). Association for Computing Machinery, New York, NY, USA, 1–14. doi:10.1145/3173574.3173951
[3] Zana Buçinca, Maja Barbara Malaya, and Krzysztof Z. Gajos. 2021. To trust or to think: Cognitive forcing functions can reduce overreliance on AI in AI-assisted decision-making. Proceedings of the ACM on Human-Computer Interaction 5, CSCW1 (2021), 1–21. doi:10.1145/3449287
[4] Adrian Bussone, Simone Stumpf, and Dympna O’Sullivan. 2015. The role of explanations on trust and reliance in clinical decision support systems. In Proceedings of the 2015 International Conference on Healthcare Informatics (ICHI). IEEE, Piscataway, NJ, USA, 160–169. doi:10.1109/ICHI.2015.26
[5] Gary Charness, Uri Gneezy, and Michael A. Kuhn. 2012. Experimental methods: Between-subject and within-subject design. Journal of Economic Behavior & Organization 81, 1 (2012), 1–8. doi:10.1016/j.jebo.2011.08.009
[6] Hao-Fei Cheng, Ruotong Wang, Zheng Zhang, Fiona O’Connell, Terrance Gray, F. Maxwell Harper, and Haiyi Zhu. 2019. Explaining decision-making algorithms through UI: Strategies to help non-expert stakeholders. In Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems (CHI ’19). Association for Computing Machinery, New York, NY, USA. doi:10.1145/3290605.3300789
Group 4 · CEN5728 Advanced HCI
24

### Notes:
Full reference list, numbered as in the paper.

<!-- Slide number: 25 -->
REFERENCES · ACM FORMAT
# References (2 of 6)
[7] Katherine Clayton, Spencer Blair, Jonathan A. Busam, Samuel Forstner, John Glance, Guy Green, Anna Kawata, Akhila Kovvuri, Jonathan Martin, Evan Morgan, Morgan Sandhu, Rachel Sang, Rachel Scholz-Bright, Austin T. Welch, Andrew G. Wolff, Amanda Zhou, and Brendan Nyhan. 2020. Real solutions for fake news? Measuring the effectiveness of general warnings and fact-check tags in reducing belief in false stories on social media. Political Behavior 42, 4 (2020), 1073–1095. doi:10.1007/s11109-019-09533-0
[8] W. G. Cochran. 1950. The comparison of percentages in matched samples. Biometrika 37, 3/4 (1950), 256–266. doi:10.1093/biomet/37.3-4.256
[9] Nils Dahlbäck, Arne Jönsson, and Lars Ahrenberg. 1993. Wizard of Oz studies — why and how. Knowledge-Based Systems 6, 4 (1993), 258–266. doi:10.1016/0950-7051(93)90017-N
[10] Jonathan Dodge, Q. Vera Liao, Yunfeng Zhang, Rachel K. E. Bellamy, and Casey Dugan. 2019. Explaining models: An empirical study of how explanations impact fairness judgment. In Proceedings of the 24th International Conference on Intelligent User Interfaces (IUI ’19). Association for Computing Machinery, New York, NY, USA, 275–285. doi:10.1145/3301275.3302310
[11] Finale Doshi-Velez and Been Kim. 2017. Towards a rigorous science of interpretable machine learning. arXiv:1702.08608. doi:10.48550/arXiv.1702.08608
[12] Mary T. Dzindolet, Scott A. Peterson, Regina A. Pomranky, Linda G. Pierce, and Hall P. Beck. 2003. The role of trust in automation reliance. International Journal of Human-Computer Studies 58, 6 (2003), 697–718. doi:10.1016/S1071-5819(03)00038-7
[13] Malin Eiband, Daniel Buschek, Alexander Kremer, and Heinrich Hussmann. 2019. The impact of placebic explanations on trust in intelligent systems. In Extended Abstracts of the 2019 CHI Conference on Human Factors in Computing Systems (CHI EA ’19). Association for Computing Machinery, New York, NY, USA, 1–6. doi:10.1145/3290607.3312787
Group 4 · CEN5728 Advanced HCI
25

### Notes:
Full reference list, numbered as in the paper.

<!-- Slide number: 26 -->
REFERENCES · ACM FORMAT
# References (3 of 6)
[14] Raymond Fok and Daniel S. Weld. 2024. In search of verifiability: Explanations rarely enable complementary performance in AI-advised decision making. AI Magazine 45, 3 (2024), 317–332. doi:10.1002/aaai.12182
[15] Milton Friedman. 1937. The use of ranks to avoid the assumption of normality implicit in the analysis of variance. J. Amer. Statist. Assoc. 32, 200 (1937), 675–701. doi:10.1080/01621459.1937.10503522
[16] Sandra G. Hart and Lowell E. Staveland. 1988. Development of NASA-TLX (Task Load Index): Results of empirical and theoretical research. In Human Mental Workload, Peter A. Hancock and Najmedin Meshkati (Eds.). Advances in Psychology, Vol. 52. North-Holland, Amsterdam, 139–183. doi:10.1016/S0166-4115(08)62386-9
[17] Kevin Anthony Hoff and Masooda Bashir. 2015. Trust in automation: Integrating empirical evidence on factors that influence trust. Human Factors 57, 3 (2015), 407–434. doi:10.1177/0018720814547570
[18] Sture Holm. 1979. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6, 2 (1979), 65–70.
[19] Jiun-Yin Jian, Ann M. Bisantz, and Colin G. Drury. 2000. Foundations for an empirically determined scale of trust in automated systems. International Journal of Cognitive Ergonomics 4, 1 (2000), 53–71. doi:10.1207/S15327566IJCE0401_04
[20] Harmanpreet Kaur, Harsha Nori, Samuel Jenkins, Rich Caruana, Hanna Wallach, and Jennifer Wortman Vaughan. 2020. Interpreting interpretability: Understanding data scientists’ use of interpretability tools for machine learning. In Proceedings of the 2020 CHI Conference on Human Factors in Computing Systems (CHI ’20). Association for Computing Machinery, New York, NY, USA. doi:10.1145/3313831.3376219
Group 4 · CEN5728 Advanced HCI
26

### Notes:
Full reference list, numbered as in the paper.

<!-- Slide number: 27 -->
REFERENCES · ACM FORMAT
# References (4 of 6)
[21] René F. Kizilcec. 2016. How much information? Effects of transparency on trust in an algorithmic interface. In Proceedings of the 2016 CHI Conference on Human Factors in Computing Systems (CHI ’16). Association for Computing Machinery, New York, NY, USA, 2390–2395. doi:10.1145/2858036.2858402
[22] Todd Kulesza, Simone Stumpf, Margaret Burnett, Sherry Yang, Irwin Kwan, and Weng-Keen Wong. 2013. Too much, too little, or just right? Ways explanations impact end users’ mental models. In Proceedings of the 2013 IEEE Symposium on Visual Languages and Human-Centric Computing (VL/HCC). IEEE, Piscataway, NJ, USA, 3–10. doi:10.1109/VLHCC.2013.6645235
[23] Ellen J. Langer, Arthur Blank, and Benzion Chanowitz. 1978. The mindlessness of ostensibly thoughtful action: The role of “placebic” information in interpersonal interaction. Journal of Personality and Social Psychology 36, 6 (1978), 635–642. doi:10.1037/0022-3514.36.6.635
[24] John D. Lee and Katrina A. See. 2004. Trust in automation: Designing for appropriate reliance. Human Factors 46, 1 (2004), 50–80. doi:10.1518/hfes.46.1.50_30392
[25] Q. Vera Liao, Daniel Gruen, and Sarah Miller. 2020. Questioning the AI: Informing design practices for explainable AI user experiences. In Proceedings of the 2020 CHI Conference on Human Factors in Computing Systems (CHI ’20). Association for Computing Machinery, New York, NY, USA. doi:10.1145/3313831.3376590
[26] Brian Y. Lim, Anind K. Dey, and Daniel Avrahami. 2009. Why and why not explanations improve the intelligibility of context-aware intelligent systems. In Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI ’09). Association for Computing Machinery, New York, NY, USA, 2119–2128. doi:10.1145/1518701.1519023
[27] Tim Miller. 2019. Explanation in artificial intelligence: Insights from the social sciences. Artificial Intelligence 267 (2019), 1–38. doi:10.1016/j.artint.2018.07.007
Group 4 · CEN5728 Advanced HCI
27

### Notes:
Full reference list, numbered as in the paper.

<!-- Slide number: 28 -->
REFERENCES · ACM FORMAT
# References (5 of 6)
[28] Kathleen L. Mosier, Linda J. Skitka, Susan Heers, and Mark Burdick. 1998. Automation bias: Decision making and performance in high-tech cockpits. The International Journal of Aviation Psychology 8, 1 (1998), 47–63. doi:10.1207/s15327108ijap0801_3
[29] Raja Parasuraman and Victor Riley. 1997. Humans and automation: Use, misuse, disuse, abuse. Human Factors 39, 2 (1997), 230–253. doi:10.1518/001872097778543886
[30] Gordon Pennycook, Adam Bear, Evan T. Collins, and David G. Rand. 2020. The implied truth effect: Attaching warnings to a subset of fake news headlines increases perceived accuracy of headlines without warnings. Management Science 66, 11 (2020), 4944–4957. doi:10.1287/mnsc.2019.3478
[31] Forough Poursabzi-Sangdeh, Daniel G. Goldstein, Jake M. Hofman, Jennifer Wortman Vaughan, and Hanna Wallach. 2021. Manipulating and measuring model interpretability. In Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems (CHI ’21). Association for Computing Machinery, New York, NY, USA. doi:10.1145/3411764.3445315
[32] Max Schemmer, Niklas Kuehl, Carina Benz, Andrea Bartos, and Gerhard Satzger. 2023. Appropriate reliance on AI advice: Conceptualization and the effect of explanations. In Proceedings of the 28th International Conference on Intelligent User Interfaces (IUI ’23). Association for Computing Machinery, New York, NY, USA, 410–422. doi:10.1145/3581641.3584066
[33] Jakob Schoeffer, Maria De-Arteaga, and Niklas Kühl. 2024. Explanations, fairness, and appropriate reliance in human-AI decision-making. In Proceedings of the 2024 CHI Conference on Human Factors in Computing Systems (CHI ’24). Association for Computing Machinery, New York, NY, USA, 1–18. doi:10.1145/3613904.3642621
[34] Linda J. Skitka, Kathleen L. Mosier, and Mark Burdick. 1999. Does automation bias decision-making? International Journal of Human-Computer Studies 51, 5 (1999), 991–1006. doi:10.1006/ijhc.1999.0252
Group 4 · CEN5728 Advanced HCI
28

### Notes:
Full reference list, numbered as in the paper.

<!-- Slide number: 29 -->
REFERENCES · ACM FORMAT
# References (6 of 6)
[35] Randall D. Spain, Ernesto A. Bustamante, and James P. Bliss. 2008. Towards an empirically developed scale for system trust: Take two. Proceedings of the Human Factors and Ergonomics Society Annual Meeting 52, 19 (2008), 1335–1339. doi:10.1177/154193120805201907
[36] Aaron Springer and Steve Whittaker. 2020. Progressive disclosure: When, why, and how do users want algorithmic transparency information? ACM Transactions on Interactive Intelligent Systems 10, 4 (2020), 1–32. doi:10.1145/3374218
[37] Helena Vasconcelos, Matthew Jörke, Madeleine Grunde-McLaughlin, Tobias Gerstenberg, Michael S. Bernstein, and Ranjay Krishna. 2023. Explanations can reduce overreliance on AI systems during decision-making. Proceedings of the ACM on Human-Computer Interaction 7, CSCW1 (2023), 1–38. doi:10.1145/3579605
[38] Sandra Wachter, Brent Mittelstadt, and Chris Russell. 2018. Counterfactual explanations without opening the black box: Automated decisions and the GDPR. Harvard Journal of Law & Technology 31, 2 (2018), 841–887.
[39] E. J. Williams. 1949. Experimental designs balanced for the estimation of residual effects of treatments. Australian Journal of Scientific Research, Series A: Physical Sciences 2, 2 (1949), 149–168. doi:10.1071/CH9490149
[40] Yunfeng Zhang, Q. Vera Liao, and Rachel K. E. Bellamy. 2020. Effect of confidence and explanation on accuracy and trust calibration in AI-assisted decision making. In Proceedings of the 2020 Conference on Fairness, Accountability, and Transparency (FAT* ’20). Association for Computing Machinery, New York, NY, USA, 295–305. doi:10.1145/3351095.3372852
[41] Zelun Tony Zhang, Felicitas Buchner, Yuanting Liu, and Andreas Butz. 2024. You can only verify when you know the answer: Feature-based explanations reduce overreliance on AI for easy decisions, but not for hard ones. In Proceedings of Mensch und Computer 2024 (MuC ’24). Association for Computing Machinery, New York, NY, USA, 156–170. doi:10.1145/3670653.3670660
Group 4 · CEN5728 Advanced HCI
29

### Notes:
Full reference list, numbered as in the paper.
