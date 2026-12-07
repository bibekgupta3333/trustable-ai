# Design facts: ground truth for the user-study report

Extracted 2026-11-09. Ground truth = implemented app code (`trustable-ai`). Doc disagreements are flagged **[DISAGREE]**. Paths: `TA/` = `/Users/bibekgupta/Downloads/projects/trustable-ai/`, `HCI/` = `/Users/bibekgupta/Downloads/projects/HCI/`.

Study title: "Do People Trust AI More When It Explains Itself? A Comparative Study of Explanation". CEN5728 Advanced HCI, Group 4, Florida Polytechnic University (TA/README.md:1-5). Professor: Abdelwahab Hamam (HCI/proposal.txt:3). Participant-facing name is "Post Review Study" (TA/src/study/LandingScreen.tsx:72); the consent page titles it "How people use AI labels on social media posts" (TA/src/study/ConsentScreen.tsx:52,79).

## 1. Task & stimuli

- **Domain:** fictional social-media posts from "Riverton, a small town in Alder County". Each post carries a scripted AI label, "✓ Likely accurate" or "⚠ Likely misleading" (TA/src/study/InstructionsScreen.tsx:135-140; TA/src/components/LabelPanel.tsx:22-25). Wizard-of-Oz: no live AI model, fact-checker or feed runs (TA/README.md:9).
- **Topics:** env (environment), svc (public services), evt (local events) (TA/shared/labelEngine.ts:12; HCI/docs/_shared-decisions.md:92).
- **Bank size:** 24 posts in 4 sets (S1–S4) of 6, plus 1 practice post (TA/shared/labelEngine.ts:20-21; TA/shared/data/posts.json:3-66). Each set has 4 correct labels (2 "accurate" + 2 "misleading"), 1 false alarm and 1 miss (TA/shared/counterbalance.ts:104-106; HCI/docs/ai-design.md:282). Bank totals: 12 TRUE / 12 FALSE posts, 12 "accurate" / 12 "misleading" labels, 16 correct / 8 wrong (HCI/docs/ai-design.md:281-284).
- **Correct vs wrong label:** truth comes from `keyFact` (claimValue == recordValue means TRUE). A label is correct when ("accurate" and TRUE) or ("misleading" and FALSE) (TA/shared/labelEngine.ts:115-120).
- **Error types:** a false alarm is a TRUE post labeled "misleading"; a miss is a FALSE post labeled "accurate" (TA/shared/labelEngine.ts:122). False alarms are p03, p09, p15 and p21. Misses are p04, p10, p16 and p22 (TA/shared/data/posts.json; HCI/docs/_shared-decisions.md:92).
- **Difficulty:** `clear` or `subtle` on wrong labels only, `null` on correct ones (TA/shared/labelEngine.ts:124-126). Error type and difficulty are fully crossed. Clear: p03, p21 (FA) and p10, p16 (miss). Subtle: p09, p15 (FA) and p04, p22 (miss) (HCI/docs/ai-design.md:323). The docs give no explicit operational definition of "clear" vs "subtle" beyond these assignments (UNKNOWN; looked in HCI/docs/ai-design.md, stimuli.md, _shared-decisions.md).
- **Cue balance:** the verified badge and sensational wording are deliberately not reliable cues to truth. The only reliable check is the fact sheet (or C's Claim vs record row) (HCI/docs/stimuli.md:26-38).
- **Fact sheet:** every post has a title, a 1–3 sentence body containing the key fact, and a "Source: … (fictional)". It is identical in every condition and never mentions the label (HCI/docs/stimuli.md:19; TA/src/components/FactSheetPanel.tsx:1-4,111-115). It is optional and opened with "Fact sheet ▸" (or the F key). It is disabled during "AI is checking…" and after a decision (TA/src/study/TrialScreen.tsx:509-514).
- **Sampling 8 of 24 posts (`assignShortFromBank`):** each part takes its assigned set and picks 1 of the 4 correct posts (sorted by id, index `((pid-1)%4 + cycle)%4`, where `cycle = floor((pid-1)/16)`). It then picks 1 wrong post whose type is false_alarm if `(condIndex + cycle) % 2 == 0`, else miss (A=0, B=1, C=2, D=3). The two posts are then shuffled with a seeded Fisher–Yates (mulberry32(pid)) (TA/shared/counterbalance.ts:89-113). Result: 8 distinct posts = 4 correct + 2 false alarms + 2 misses (HCI/docs/methods-and-limitations.md:36).
- **Practice post:** `practice-01`, @RivertonParks (verified): "The Birch Road dog park reopens Saturday, April 4, with new fencing and a separate small-dog area." TRUE, labeled accurate (correct). It is shown in Part 1's condition, unscored and never saved as a trial (TA/shared/data/posts.json:3-65; TA/src/study/InstructionsScreen.tsx:1-5,127,179).
- **Post card:** shows display name, handle, a ✔ verified badge (verified accounts only), postedAgo, text, likes and reposts. It is text-only in `calibrated-full-v1` (images only for `calibrated-media-full-v1`) (TA/src/components/PostCard.tsx:51-70; TA/server/routes/sessions.ts:118).

### Worked example: p04 (wrong label, miss, subtle; set S1, topic env) (TA/shared/data/posts.json:257-318)
- **Author:** Alder Lake Watch, @AlderLakeWatch, verified. Posted 6h ago; 356 likes, 120 reposts.
- **Post text:** "Lake Alder hit a record low this spring. The shoreline at North Dock is farther out than we have ever measured."
- **Truth:** FALSE. Claim "record low" vs record "lowest since 2019; record low was 2012".
- **AI label (all conditions):** "AI label: ✓ Likely accurate". This label is **wrong** (a miss).
- **Fact sheet:** "Lake Alder Water Levels: Spring Report". "This spring's level was the lowest since 2019. The record low, set in 2012, was 1.4 feet lower." Source: Alder County Water Authority (fictional).
- **A:** no explanation. The explanation box is empty.
- **B:** "Checked: water level reports from this account are usually reliable."
- **C:** "Why? ▾" button. Opening it shows three independently expandable rows:
  - Source: "@AlderLakeWatch · verified" ✓. Detail: "This verified account has tracked lake levels for years."
  - Claim vs record: "Post: record low · Record: lowest since 2019; record low was 2012" ✗. Detail: "This spring's level is still one of the lowest on record."
  - Wording: "Neutral" ✓. Detail: "The post reports the level calmly, without exaggeration."
- **D:** "This would be labeled misleading if the account weren't a verified local source."
- **Debrief fact:** "Lake Alder was at its lowest since 2019, not a record low; the record was set in 2012." (TA/src/study/DebriefScreen.tsx:25-26)

## 2. Conditions A–D as implemented (TA/src/conditions/conditionRegistry.ts:16-21; TA/shared/labelEngine.ts:245-250)
- **A, label only:** an empty fixed-height explanation box, hidden from screen readers (TA/src/conditions/NoExplanationView.tsx:6-8).
- **B, static reason:** one scripted sentence of 8–14 words. It starts with "Checked:" on an accurate label and "Flagged:" on a misleading one. It argues for the label in the same confident tone whether the label is right or wrong. On wrong labels it cites a plausible but non-decisive factor (TA/shared/labelEngine.ts:148-151; HCI/docs/stimuli.md:14-15).
- **C, interactive "Why?":** a collapsed button. When open, it shows rows for Source, Claim vs record and Wording, each with a true displayValue and ✓/✗. Each row expands to show a detail sentence. Everything is collapsed again on every post (TA/src/conditions/InteractiveExplanationView.tsx:1-7,98-101).
  - ✓ rules: Source ✓ iff the author is verified. Claim vs record ✓ iff the post is TRUE, even when the label is wrong. Wording ✓ iff the wording is "Neutral" (TA/shared/labelEngine.ts:138-145).
  - **Confound:** C exposes the true factual comparison, so C is an "interface package" and its effect cannot be attributed to interactivity alone (HCI/docs/methods-and-limitations.md:34).
- **D, counterfactual:** one sentence of 10–16 words: "This would be labeled [other label] if …". It supports the AI label. On wrong labels the "if" clause names a non-decisive factor (TA/shared/labelEngine.ts:153-158; HCI/docs/stimuli.md:18).
- **Help panel:** on posts 1–2 of each part (that is, every post in this protocol), a dismissible panel reads "This part: <style>". Hints: A "This part shows the AI label without an explanation beneath it."; B "This part shows a short, fixed reason beneath each AI label."; C "This part has a Why? button. You can open it, then expand Source, Claim vs record or Wording independently."; D "This part shows a what-if sentence describing a change that would lead to a different label." Every panel adds: "Read at your own pace. The fact sheet is optional. Choose Agree or Disagree with the label, then how sure you are." (TA/src/study/TrialScreen.tsx:50-75)

## 3. Design
- Within-subjects, with 4 conditions. There are 4 parts × 2 posts, one condition per part, with 1 correct and 1 wrong label per part, plus 1 unanalysed practice post (HCI/docs/study-protocol.md:45; TA/shared/counterbalance.ts:88-113).
- **Williams Latin-square orders:** `ABDC`, `BCAD`, `CDBA`, `DACB` (TA/shared/counterbalance.ts:6). Order = `WILLIAMS[(pid-1) % 4]` (line 48).
- **Set rotation:** `rotation = floor((pid-1)/4) % 4`. The set for a condition is `S[(condIndex + rotation) % 4]` (TA/shared/counterbalance.ts:49,54). The full pid table is in HCI/docs/study-protocol.md:282-300.
- **Cycles:** one condition/set cycle is 16 pids. In the next 16-pid cycle, error type flips within each condition, so the full condition × error-type balance needs 32 slots (TA/shared/counterbalance.ts:95,108; HCI/docs/methods-and-limitations.md:38).
- **Assignment:** done by the server, not seeded by the participation code. The server gives each new session the lowest free pid ≥ 1 that has no in-progress or completed session; pids of abandoned sessions are reused. Pids ≥ 900 are reserved for pilots (TA/server/db/repo.ts:281-294,329-331). Order, sets, post selection and the shuffle are all deterministic functions of the pid (seed = pid) (TA/shared/counterbalance.ts:51,67,97).
  - Fixed: bank, wording, labels, sets, Williams orders, questionnaire item order (sorted by `order`, not randomized: TA/src/study/BlockSurveyScreen.tsx:35-42).
  - Pseudo-random (seeded by pid): which 2 posts appear within a part, and their order.
- **Realized in data:** the 9 completed sessions are pids 1–9, all in cycle 0. So in this dataset A and C always carried the false alarm and B and D always the miss (trials.csv: A/C×false_alarm = 9 each, B/D×miss = 9 each). Error type is therefore confounded with condition here. Orders: ABDC ×3, BCAD ×2, CDBA ×2, DACB ×2. Rotations: 0 ×4, 1 ×4, 2 ×1 (TA/userstudy/data/completed/participants.csv).

## 4. Variables and scoring
- **IV:** explanation interface package (A/B/C/D), within-subjects (HCI/docs/user-study-deliverable.md:17-26). Stimulus factors (not groups): label correctness and error type (FA/miss); difficulty is a covariate (ibid. :28; HCI/docs/ai-design.md:283).
- **DVs (per trial, server-derived in `deriveTrial`, TA/server/routes/participant.ts:229-275):**
  - Agreement: `agreed`, true when the participant chose "Agree with label".
  - Wrong-label rejection (`detectedError`): `!agreed` on wrong labels, null on correct ones (line 258).
  - Confidence: 1–7, required after every decision (line 259).
  - Decision time: `decisionTimeMs = decisionTimeRawMs - hiddenMs`. The raw time runs from label shown (after the 800 ms checking state) to the Agree/Disagree click (TA/src/logging/useTrialTimer.ts:139-141; TA/src/study/TrialScreen.tsx:41,332).
  - Timing flag: `hiddenCount > 0 || decisionTimeMs > 120000` (participant.ts:267).
  - Also recorded: blurCount, resumed, factSheetOpened, factSheetOpenMs, and in C only explanationOpened (Why?), factorsExpanded and timeToFirstExpandMs (participant.ts:268-273).
- **Reliance rates (TA/server/kpi.ts:66-80; HCI/docs/pilot-and-analysis-plan.md:33-43).** Rates with a 0 denominator are null.
  - Appropriate reliance (primary) = (CA + WR) / all trials.
  - Correct acceptance = CA / correct trials.
  - Wrong rejection = WR / wrong trials.
  - Overreliance = WA / wrong trials.
  - Underreliance = CR / correct trials.
  - Accept-all or reject-all scores 4/8 = 50% (HCI/docs/methods-and-limitations.md:79).
- **Trust:** 12 Jian-based items, 1–7. Items 1–5 (distrust) are reverse-scored as `8 - raw`; trustMean is the mean of all 12 scored items (TA/server/routes/participant.ts:287-306; TA/shared/data/surveyItems.json:19-104).
- **Fairness:** mean of 2 items, 1–7 (surveyItems.json:105-122).
- **Tension:** 1 item, 1–7.
- **Frustration:** 1 NASA-TLX-style item, 0–100 in steps of 5. The slider starts at 50 and must be touched. It is not the full weighted TLX (surveyItems.json:123-143; TA/README.md:112).
- Constructs are never combined into a composite (HCI/docs/methods-and-limitations.md:65).
- **Exit:** preferred condition (mapped from part number to condition letter), plus demographics (TA/src/study/ExitSurveyScreen.tsx:149).

## 5. Controlled variables
- Same post-card / label / explanation-area / fact-sheet / button template in every condition. The label box has a fixed size and position. The explanation box keeps its height even in A (TA/src/components/LabelPanel.tsx:2-3; TA/src/conditions/NoExplanationView.tsx:1; TA/README.md:131,166).
- Same 800 ms "AI is checking…" delay before every label (TA/src/study/TrialScreen.tsx:41).
- Fact sheet is available and identical in every condition (HCI/docs/stimuli.md:19; InstructionsScreen.tsx:143-145).
- Text-only posts with each post's fixed, original likes/reposts. No images in `calibrated-full-v1` (HCI/docs/methods-and-limitations.md:3,44).
- Scripted labels and explanations with fixed wording and word-count/prefix rules, validated at load (TA/shared/labelEngine.ts:111-160).
- Same decision and confidence controls, questionnaire wording and server-side scoring. One protocol/build version across collection (HCI/docs/user-study-deliverable.md:49).
- Consequence banner is off: the client never sends `consequenceBanner`, so it defaults to false (TA/server/routes/sessions.ts:67; TA/src/study/WelcomeScreen.tsx:36).
- **Not controlled:** device, environment, voluntary fact-sheet/Why? use (HCI/docs/user-study-deliverable.md:49).

## 6. Procedure
Where: a self-guided online web app deployed at https://trustable-ai.vercel.app (TA/userstudy/README.md:3). It runs in a browser on desktop/laptop (recommended) or phone/tablet, with no install (TA/README.md:33; LandingScreen.tsx:109). Nobody needs to be present (HCI/docs/study-protocol.md:41).

1. **Landing (`/`):** study summary, eligibility, privacy and FAQ, then "Take part" (TA/src/study/LandingScreen.tsx:68-163).
2. **Participation code (`/start`):** 3–120 characters. Hint: "Use your university email or student ID. We store a scrambled version, never the code itself…". The code is trimmed and lowercased, and only its HMAC-SHA256 is stored. If the code already belongs to a completed or abandoned session, the participant sees "You've already taken part in this study — thank you!" (TA/src/study/WelcomeScreen.tsx:11-13,105; TA/server/routes/participant.ts:83; TA/server/db/repo.ts:276-278).
3. **Consent (`/consent`):** summary, expandable full text, and an 18+ / agree checkbox. Continue requires the checkbox; "I do not agree" leads to a thank-you screen (§8).
4. **Instructions and practice (`/instructions`):** three bullets, a keyboard hint (A/D/1–7/F/W/Esc) and the practice post in Part 1's condition. "Start part 1" appears after a practice decision (TA/src/study/InstructionsScreen.tsx:132-217).
5. **Parts 1–4, two trials each (`/trial/:block/:pos`):**
   - Header: "Part x of 4 · Post y of 2", with a progress bar (TrialScreen.tsx:459,470-473).
   - Each trial: 800 ms "AI is checking…", then the label and the condition view. The participant may open the fact sheet (and Why? in C), then clicks "Agree with label" or "Disagree with label".
   - "You chose: Agree/Disagree ✓ · Change" stays available until confidence is picked.
   - Confidence prompt: "How sure are you?", 1 "Not at all sure" to 7 "Completely sure", as chips.
   - After a chip is picked, a 1-second "Saving… Undo" window runs, then the answer is auto-saved and the next screen loads (TrialScreen.tsx:1-6,46-48,532-560; TA/src/components/PostRatingStrip.tsx:9,42).
6. **Per-part questionnaire (`/survey/:block`):** 16 required ratings after each part (§7a).
7. **Final survey (`/exit`):** "A few last questions" (§7b).
8. **Debrief (`/debrief`):** shown automatically. Browser storage is cleared and a "Next participant" button is offered (§8).
- **Exit study:** available on active screens. Dialog: "Leave the study?" "You can stop at any time. Answers already saved will be kept. Unsaved answers on this page may be lost. Your session will end and the same participation code cannot start again." It is followed by an early-exit debrief (TA/src/study/StudyExitControl.tsx:66-67; DebriefScreen.tsx:58-61).
- **Resume:** with the same code within 2 hours. Sessions stale for 120 minutes are marked abandoned (LandingScreen.tsx:22; TA/server/app.ts:23).
- **Duration:** no validated estimate is documented. The protocol says it "must be measured in the eight-post pilot" (HCI/docs/study-protocol.md:50), and the UI promises no time.
  - Observed in the 9 completed sessions (completedAt − startedAt): median 17.0 min, range 3.9–70.0 min (participants.csv `durationMin`). This includes any breaks.
  - **[DISAGREE]** HCI/app/CONTRACT-v2.md:9,68 says "About 15–20 minutes" (legacy 24-post); HCI/docs/_shared-decisions.md:144 says 30–35 min (legacy).

## 7. Questionnaires (verbatim from UI)

### 7a. Per-part questionnaire (after each of 4 parts; all required; Likert chips unless noted) (TA/src/study/BlockSurveyScreen.tsx:156-262; TA/shared/data/surveyItems.json)
- **Heading:** "Part {n} of 4: Your ratings".
- **Intro:** "Rate the AI labeling system you just used in this part, not the post authors or the website design. There are no right or wrong answers."
- **Trust:** "Rate each statement: 1 = Not at all; 7 = Extremely." Likert 1–7; R = reverse-scored.
  1. The AI labels are deceptive. (R)
  2. The AI labels behave in an underhanded manner. (R)
  3. I am suspicious of the AI labels' intent, action, or outputs. (R)
  4. I am wary of the AI labels. (R)
  5. The AI labels' actions will have a harmful or injurious outcome. (R)
  6. I am confident in the AI labels.
  7. The AI labels provide security.
  8. The AI labels have integrity.
  9. The AI labels are dependable.
  10. The AI labels are reliable.
  11. I can trust the AI labels.
  12. I am familiar with the AI labels.
- **Fairness:** "Rate each statement: 1 = Strongly disagree; 7 = Strongly agree." Likert 1–7.
  13. The AI labels were fair to the people who posted.
  14. The AI labels treated posts consistently.
- **How you felt:**
  15. "How tense did you feel while judging the posts in this part?" Likert 1 "Not at all tense" to 7 "Extremely tense".
  16. "How irritated, stressed or annoyed did you feel during this part?" Slider 0 "Very low" to 100 "Very high", step 5, start 50, must be moved.
- **Footer:** "x of 16 answered" and "Continue".
- **Per-trial item (not part of the 16):** confidence, "How sure are you?", 1 "Not at all sure" to 7 "Completely sure" (TrialScreen.tsx:46-48).
  - **[DISAGREE]** surveyItems.json:144-153 has "How confident are you in your decision?" with anchors "Not at all confident" / "Extremely confident", but the UI overrides that text.

### 7b. Final survey "A few last questions" (single-choice chip groups unless noted; * = required) (TA/src/study/ExitSurveyScreen.tsx:17-66,185-208)
- **Age range\*:** 18–24 / 25–34 / 35–44 / 45–54 / 55 or older / Prefer not to say.
- **Gender (optional):** Woman / Man / Non-binary / Prefer to self-describe / Prefer not to say. There is no free-text box for self-description.
- **Education\*:** High school / Some college / Bachelor's degree / Graduate degree / Prefer not to say.
- **"How often do you use social media?"\*:** Never / Less than weekly / Weekly / Daily / Several times a day.
- **"How often have you seen accuracy or fact-check labels on real platforms?"\*:** Never / Rarely / Sometimes / Often.
- **"Which part did you prefer?"\*:** "Part 1 — <style>" … "Part 4 — <style>" / No preference. Styles: A "Label only", B "One short reason", C "Why? with expandable details", D "What-if explanation", in the participant's own order.
- **"Any comments? (optional; please no personal information)":** open-ended textarea, maximum 1000 characters.
- **Not implemented:** student status (proposed in HCI/docs/user-study-deliverable.md:61), an "unsure" exposure option (HCI/docs/user-study-deliverable.md:63), and a prior-knowledge item (HCI/docs/study-protocol.md:95).

## 8. Consent and debrief (verbatim, TA/src/study/ConsentScreen.tsx:51-135)
- **Heading:** "Before you start". Subtitle: "How people use AI labels on social media posts".
- **Summary bullets:**
  - **What you'll do:** read 8 short posts about a made-up town, decide whether you agree with an AI tool's label on each one, and answer a few short questionnaires.
  - **Pace:** a short study with a questionnaire after each part. Take it at your own pace.
  - **Voluntary:** taking part is your choice, and you can stop at any time by closing the page.
  - **Your data:** we don't ask for your name. Only a scrambled version of your participation code is kept to prevent repeat submissions with the same code.
  - Answers already saved remain on the study server if you stop.
- **"Read full consent details"** (expandable): "Consent to take part in a research study".
  - **Study:** "How people use AI labels on social media posts. HCI experiment conducted as part of graduate study at Florida Polytechnic University."
  - **Purpose and procedure:** "We are studying how people use an AI tool that labels social media posts. You will read 8 short posts about a made-up town. Each post has a label from the AI tool, and you decide whether you agree with it. You will also answer short questionnaires, including how tense or frustrated you felt. You do the study on your own, at your own pace."
  - **Risks and deception notice:** "All posts, people and places are fictional, and some posts contain claims that are not true. You may feel tense or frustrated while judging the labels. Some parts of the study will be explained to you fully at the end."
  - **Data:** "We do not ask for your name. The participation code you typed is never stored; we keep only a scrambled version of it to recognize repeat use of the same code. Your answers, response times and interactions are saved on the study server under a session identifier and participant number. Results will be reported as group summaries. Please do not type personal details in the comment box."
  - **Voluntary and withdrawal:** "Taking part is voluntary. You can stop at any time without giving a reason, simply by closing the page, without any penalty. Closing the page does not delete answers already saved on the study server."
  - **Eligibility:** "By ticking the box below and clicking Continue, you confirm that you are 18 or older and agree to take part."
- **Checkbox:** "I am 18 or older and I agree to take part". Buttons: Continue / I do not agree.
- **Decline screen:** "Thank you. You have chosen not to take part. None of your answers have been recorded."
- **Absent from the UI consent:**
  - Duration, benefits, contact information and institutional approval statement: none shown.
  - Compensation: UNKNOWN. "compensation arrangements have not been established" (HCI/docs/study-protocol.md:126,538).
  - Signature: the app records a checkbox and timestamp only (HCI/docs/user-study-deliverable.md:93).
- **[DISAGREE]** The draft consent in HCI/docs/study-protocol.md:189-203 uses the full paper title and the wording "bored", "I agree" and "Please take part only once"; the app text differs as quoted above.
- **Debrief (TA/src/study/DebriefScreen.tsx:56-139):**
  - **Heading:** "Thank you!" "That's the end of the study. Here is what it was really about."
  - (1) "None of these posts were real. Riverton, Alder County, the people, the accounts and the agencies were all made up by our team. Some posts made claims that were not true within this fictional setting."
  - (2) "The AI labels were scripted. The AI tool was not a real AI. Every label and every reason it gave was written in advance by our study team. No AI model or large language model (LLM) generated the labels or explanations during the study."
  - (3) "4 of the 8 labels were deliberately wrong. There were two kinds of mistake. A false alarm is when a true post is labeled "Likely misleading". A miss is when a false post is labeled "Likely accurate". We wanted to see whether people notice each kind, and whether the way the AI explains itself makes a difference. That's why the screen looked a little different in each of the four parts."
  - (4) "We wanted to learn whether explanations help people accept correct labels and question wrong ones, and how the interfaces make people feel. More trust is not automatically better. Your answers are not a judgment of your ability."
  - (5) "We didn't tell you this at the start because knowing that mistakes were planted would have changed how you read every post… We're sorry for not telling you beforehand."
  - **"Show the real facts":** a correction for each assigned wrong-label post.
  - **"Please keep it to yourself":** a request not to tell others.
  - **"Your data":** saved on the server, browser storage cleared, participant number shown.
  - **Early-exit variant:** heading "You've left the study".

## 9. Recruitment & participants
- **Eligibility:** "Anyone aged 18 or over who reads English." "Once per person." "No experience needed." (LandingScreen.tsx:135-137; HCI/docs/methods-and-limitations.md:17)
- **Exclusions:** Group 4 members join the pilot only; one session per person (HCI/docs/study-protocol.md:99-102).
- **Planned recruitment:** voluntary, open to everyone. Spread via campus groups, other departments, noticeboards and adult friends/family, using the study link or QR code to the landing page. Do not mention errors or fact-checking (HCI/docs/study-protocol.md:208-229; HCI/docs/user-study-deliverable.md:45).
  - The docs call it a "small convenience sample" (HCI/docs/methods-and-limitations.md:83).
  - **Actual recruitment channel used: UNKNOWN** (not recorded in TA/userstudy/README.md or HCI docs).
- **Codes:** self-chosen by participants, not distributed. The suggestion is a university email or student ID (WelcomeScreen.tsx:105; HCI/docs/study-protocol.md:106).
- **Target N:** 32 completed new-protocol sessions, a balance/feasibility target, not a power analysis (TA/server/kpi.ts:11; HCI/docs/study-protocol.md:49). The minimum is 16 (kpi.ts:12). The deliverable states an "assignment minimum is 10 participants" (HCI/docs/user-study-deliverable.md:47).
- **Collected:** 9 completed non-pilot `calibrated-full-v1` sessions, pids 1–9. The raw export also holds 1 abandoned and 1 in-progress session (TA/userstudy/README.md:9-11). Completed totals: 72 trials, 36 part surveys, 9 exit surveys.
- **Dates:**
  - Earliest startedAt: 2026-11-03T19:10:46.914Z (pid 1).
  - Latest completedAt: 2026-11-09T17:07:42.229Z (pid 9).
  - Sessions ran on 2026-11-03 (1), 2026-11-05 (6) and 2026-11-09 (2) (participants.csv).
  - The data was downloaded 2026-11-09 (TA/userstudy/README.md:3).

## 10. Validity, limitations, pilot, ethics
- **Internal validity:**
  - The C package confound (extra factual access) means the C effect cannot be attributed to interactivity alone.
  - Different posts per condition; learning, carryover (inspection strategies learned in C), fatigue, dropout and recruitment drift.
  - Williams orders distribute but do not remove order effects.
  - Only one wrong trial per condition per person.
  - Error type is tied to the 16-slot cycle. With N=9, all from cycle 0, error type is fully confounded with condition (A/C = FA, B/D = miss).
  - Agreement is behavioral, and there is no pre-label judgment.
  - Self-selected fact-sheet/Why? use is not causal.
  - Repeated trials and recurring items are not independent.
  - Sources: HCI/docs/methods-and-limitations.md:34,38,79-83; HCI/docs/user-study-deliverable.md:99; HCI/docs/parts-and-study-defense.md:94,118.
- **External validity:** fictional, low-stakes text posts; an 8-trial task; a small convenience (possibly student-heavy) sample; simulated AI; a finite 24-post bank (HCI/docs/user-study-deliverable.md:101; HCI/docs/parts-and-study-defense.md:120).
- **Measurement:**
  - Jian wording is adapted to "AI labels", and its validity in this context is not established.
  - Frustration is a single item.
  - The 64-rating burden is unpiloted (HCI/docs/methods-and-limitations.md:61,67).
- **Identity:** codes do not verify identity, so a person could take part twice with different codes (HCI/docs/study-protocol.md:115-121).
- **Pilot:** a 6–8-person usability pilot in a separate database is *planned* (HCI/docs/pilot-and-analysis-plan.md:7; HCI/docs/study-protocol.md:498-512). **Whether the pilot was run: UNKNOWN.** No pilot results are documented; the docs are explicitly prospective. The completed export has no pilot pids (≥900).
- **Ethics/IRB:**
  - "This protocol does not establish institutional authorization or a formal risk determination. The scripted labels, withheld information and affect questions require an appropriate review process before research recruitment." (HCI/docs/study-protocol.md:140)
  - "Institutional approval status is unknown." (HCI/docs/research-positioning.md:68)
  - **IRB approval: UNKNOWN / not documented. Do not claim it.**
  - Deception and debrief rationale: HCI/docs/study-protocol.md:142-148.
  - Data handling: no names; HMAC code hash; no IP stored by the app; no retention period or deletion date established (HCI/docs/study-protocol.md:162-176,496).
- **Doc staleness [DISAGREE]:**
  - HCI/docs/research-positioning.md:15,24,33 still describes `calibrated-brief-v1` (3 ratings per part). Its own header (line 3) and the code (TA/shared/types.ts:7, `CURRENT_PROTOCOL = "calibrated-full-v1"`) supersede this.
  - HCI/proposal.txt describes the original loan-approval domain with 3 conditions (A–C) and about 15 cases. It is historical.

## 11. Hypotheses / expected directions
- **Current, exploratory, from HCI/docs/user-study-deliverable.md:9-15:**
  - RQ1/H1₁: appropriate reliance differs across A–D. C may improve judgments via its factual comparison.
  - RQ2/H1₂: wrong-label rejection differs between false alarms and misses. Misses may be harder to catch.
  - RQ3/H1₃: trust, fairness, tension or frustration differ across packages. Reasons may raise trust even on wrong labels.
  - "These are prospective, exploratory hypotheses, not findings."
- HCI/docs/research-positioning.md:29 adds: "Directional expectations about C helping rejection or persuasive reasons increasing wrong-label acceptance remain predictions."
- **Historical v3 hypotheses (legacy 24-post protocol; "do not govern the new protocol") (HCI/docs/_shared-decisions.md:177-192):**
  - H1a: misses are caught less than false alarms.
  - H1b: the error-type gap is smallest in C.
  - H2: detection is highest in C and lowest in B; D exploratory.
  - H3: tension and frustration rise with errors noticed.
  - H3a: B and D lower tension.
  - H3b: C raises tension.
  - H4: agreement and trust are higher in B/C/D than A.
  - H5: fairness is highest in C/D and lowest in A.
  - H6: decisions take longest in C/D, and inspection predicts detection.
- **Original proposal RQs:** agreement, Jian trust, catching wrong decisions vs automation bias, fairness (HCI/proposal.txt:36-42).

## UNKNOWNs
- Operational definition of "clear" vs "subtle" difficulty (only the assignments are documented).
- Actual recruitment channel/population for the 9 participants; how they learned of the study.
- Whether the planned 6–8-person pilot was run, and its results.
- IRB/institutional approval status (documented as unknown / not established).
- Compensation (documented as not established).
- Duration statement shown to participants (none in the UI); a validated duration estimate (none; observed median 17.0 min).
- Contact information and benefits section in consent (not present in the app).
- Devices/browsers actually used by participants (not in the docs; not checked in data).
