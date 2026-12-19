# Multi-session interaction demo

User **Priya** talks to Atlas in three separate sessions. Each session creates a **new agent instance** (working memory empty); continuity comes only from session memory (SQLite) and long-term memory (Chroma).

## Session 1 (Monday): planning the move

<details><summary>Upfront context loaded at session start</summary>

```
<upfront_context>
Preferences: none
Open tasks: none
Completed tasks: []
Summary of earlier conversations: none
Long-term memories:
- none
</upfront_context>
```
</details>

**Priya:** Hi, I'm Priya. The company asked me to relocate from Chicago to the Austin office. I'm moving with my husband and our two kids, and my start date in Austin is February 1, 2027.

**Atlas:** Hi Priya, congratulations on the move. Here's what the relocation policy says for your situation:

- **Lump-sum allowance:** $12,000 for employees moving with dependents. It's taxable and paid in the first payroll after your Austin start date. [S1]
- **Eligibility:** Moving more than 50 miles at the company's request qualifies you for support. Your director must approve before any expenses are booked. [S2]
- **Moving company:** Packing, shipping, and up to 30 days of storage are paid directly by the company through Atlas Movers and don't count against the lump sum. [S2]
- **Temporary housing:** Up to 30 nights are covered through the travel desk. Extensions need HR approval. [S4]
- **Repayment:** If you leave voluntarily within 12 months, you repay 100% of the allowance. Between 12 and 24 months, 50%. [S3]

I've tracked this move as a task. Next, I'd suggest confirming your director's approval, then booking the moving company and temporary housing. Would you like help with the benefits re-enrollment for your family's coverage?

<sub>tools: search_knowledge({"query": "relocation allowance and eligibility for family members"}), search_knowledge({"query": "relocation timeline and lump sum payment for relocation to ), update_task({"task": "Chicago to Austin relocation (start date Feb 1, 2027)", "sta) · sources: [S1] relocation-policy.md › Relocation allowance; [S2] relocation-policy.md › Eligibility; [S3] relocation-policy.md › Repayment; [S4] relocation-policy.md › Temporary housing; [S1] relocation-policy.md › Relocation allowance; [S2] relocation-policy.md › Moving company; [S3] relocation-policy.md › Eligibility; [S4] relocation-policy.md › Repayment · filtered: {"low_relevance": 0, "duplicate": 0, "budget": 5}</sub>

**Priya:** How much relocation money will I get, and when is it paid?

**Atlas:** You'll receive a **$12,000** lump sum, since you're moving with dependents. It's taxable and paid in the first payroll after your Austin start date, so for February 1, 2027, that would be the first payroll on or after that date. [S1]

I also need to correct my earlier citations. The repayment terms are in the Repayment section [S2], and the moving company and eligibility details are in their own sections [S3, S4]. My earlier labels were off. The temporary housing details I gave before didn't appear in this search, so I'll verify them before you rely on them.

<sub>tools: search_knowledge({"query": "relocation allowance amount and when lump sum is paid"}) · sources: [S1] relocation-policy.md › Relocation allowance; [S2] relocation-policy.md › Repayment; [S3] relocation-policy.md › Moving company; [S4] relocation-policy.md › Eligibility · filtered: {"low_relevance": 0, "duplicate": 0, "budget": 5}</sub>

**Priya:** Please keep your answers short and in bullet points from now on. Track my relocation tasks for me.

**Atlas:** Saved. I'm tracking your move as an in-progress task.

**Your relocation to-do list:**
- Confirm director approval
- Book Atlas Movers (packing, shipping, storage)
- Book temporary housing through the travel desk
- Expect the $12,000 lump sum in the first payroll after Feb 1, 2027

**Correction:** My earlier source labels were unreliable. I can't confirm which section each claim came from, and the temporary housing details weren't in the search results. I'll re-verify the policy before you rely on them.

<sub>tools: save_preference({"key": "response_style", "value": "Short answers in bullet points"}), update_task({"task": "Chicago to Austin relocation (start date Feb 1, 2027): track) · sources: -</sub>

**End of session: memory consolidation**

- `stored`: User's name is Priya.
- `stored`: User is relocating from the Chicago office to the Austin office at the company's request.
- `stored`: User is moving with her husband and two children.
- `stored`: User's Austin start date is February 1, 2027.
- `stored`: User prefers short answers in bullet points.
- `stored`: User wants the assistant to track her relocation tasks and would like help with benefits re-enrollment for her family's coverage.

## Session 2 (Wednesday): benefits

<details><summary>Upfront context loaded at session start</summary>

```
<upfront_context>
Preferences: {"response_style": "Short answers in bullet points"}
Open tasks: [{"task": "Chicago to Austin relocation (start date Feb 1, 2027)", "status": "in_progress", "note": "Moving with husband and two children. Reviewing relocation allowance, family benefits, and timeline."}, {"task": "Chicago to Austin relocation (start date Feb 1, 2027): track relocation tasks", "status": "in_progress", "note": "Next: confirm director approval; book Atlas Movers; book temporary housing via travel desk; verify policy citations and temporary housing details."}]
Completed tasks: []
Summary of earlier conversations: none
Long-term memories:
- User's name is Priya. [memory]
- User is relocating from the Chicago office to the Austin office at the company's request. [memory]
- User is moving with her husband and two children. [memory]
- User's Austin start date is February 1, 2027. [memory]
- User prefers short answers in bullet points. [memory]
- User wants the assistant to track her relocation tasks and would like help with benefits re-enrollment for her family's coverage. [memory]
</upfront_context>
```
</details>

**Priya:** Back again. Since I'm moving states, do I need to redo my benefits, and by when?

**Atlas:** Yes, you should review your benefits. Moving to a new state is a qualifying life event.

- **Deadline:** 30 days from the event to change elections in the Benefits Portal. [benefits-guide.md › Enrollment window]
- **Timing:** The policy doesn't say whether the clock starts at your move or at your Feb 1, 2027 start date. Plan to finish by about 30 days after your move, and confirm the exact date with HR.
- **Doctors:** Medical networks differ by state, so check that your doctors and your children's pediatrician are in-network in Austin. [benefits-guide.md › Moving to a new state]

Also, the temporary housing details are now verified: up to 30 nights through the travel desk, with extensions requiring HR approval. [relocation-policy.md › Temporary housing]

<sub>tools: search_knowledge({"query": "benefits re-enrollment after relocation to another state de), search_knowledge({"query": "temporary housing travel desk nights relocation"}), update_task({"task": "Chicago to Austin relocation (start date Feb 1, 2027): track) · sources: [S1] benefits-guide.md › Enrollment window; [S2] benefits-guide.md › Moving to a new state; [S3] relocation-policy.md › Eligibility; [S4] relocation-policy.md › Relocation allowance; [S1] relocation-policy.md › Temporary housing; [S2] relocation-policy.md › Relocation allowance; [S3] relocation-policy.md › Repayment; [S4] relocation-policy.md › Eligibility · filtered: {"low_relevance": 0, "duplicate": 0, "budget": 5}</sub>

**Priya:** Which medical plan would be cheaper for my family, and is there help with daycare costs?

**Atlas:** **Medical plans (family coverage):**
- **HSA Saver:** $240/mo, about $2,880/yr. $3,000 family deductible. Company adds $1,500/yr to your family HSA. [S1]
- **PPO Plus:** $520/mo, about $6,240/yr. Deductible not stated in the handbook. [S1]
- **Likely cheaper:** HSA Saver, by about $3,360/yr in premiums, before out-of-pocket costs. Compare your expected medical use, and check the PPO deductible in the portal.

**Daycare:**
- **Dependent Care FSA:** up to $5,000/household/yr, pre-tax. It's a tax saving, not a payment. [S1 in daycare search]
- Enroll during your 30-day window. [benefits-guide.md › Enrollment window]

**Also:**
- Confirm your Austin doctors are in-network for either plan. [benefits-guide.md › Moving to a new state]

<sub>tools: search_knowledge({"query": "medical plan options premiums family coverage cost comparis), search_knowledge({"query": "daycare dependent care assistance reimbursement"}), search_knowledge({"query": "temporary housing travel desk nights extension"}) · sources: [S1] benefits-guide.md › Medical plans; [S2] benefits-guide.md › Moving to a new state; [S3] benefits-guide.md › Dependent care; [S4] benefits-guide.md › Enrollment window; [S1] benefits-guide.md › Dependent care; [S2] benefits-guide.md › Medical plans; [S1] relocation-policy.md › Temporary housing; [S2] equipment-and-remote.md › Home office stipend; [S3] relocation-policy.md › Eligibility; [S4] pto-policy.md › Moving days · filtered: {"low_relevance": 0, "duplicate": 0, "budget": 4}</sub>

**Priya:** I'll go with the HSA Saver plan. Mark that decision.

**Atlas:** - **Decision saved:** HSA Saver for family coverage. I marked the task done.
- **Confirmed:** $240/mo family premium, $3,000 family deductible, and $1,500/yr company contribution to your HSA. [S1]
- **Daycare:** Dependent Care FSA covers up to $5,000/household/yr, pre-tax. [S2]
- **Correction:** I earlier cited the daycare info as "S1." It's [S2].
- **Still open:**
  - Enroll in the Benefits Portal within 30 days of the qualifying event.
  - Confirm your Austin doctors are in-network for HSA Saver.
  - Decide on the Dependent Care FSA.
- **Also:** Packing, shipping, and up to 30 days of storage are paid directly by the company through Atlas Movers. [S3]

<sub>tools: update_task({"task": "Chicago to Austin relocation: benefits re-enrollment, medica), search_knowledge({"query": "HSA Saver family premium deductible company HSA contributio) · sources: [S1] benefits-guide.md › Medical plans; [S2] benefits-guide.md › Dependent care; [S3] relocation-policy.md › Moving company; [S4] pto-policy.md › Moving days · filtered: {"low_relevance": 6, "duplicate": 0, "budget": 2}</sub>

**End of session: memory consolidation**

- `stored`: User is Priya, relocating from the Chicago office to the Austin office with her husband and two children.
- `duplicate_skipped`: User's Austin start date is February 1, 2027.
- `stored`: User chose the HSA Saver medical plan for her family.
- `stored`: User has not yet decided whether to enroll in the Dependent Care FSA.
- `stored`: User asked for short answers in bullet points and for her relocation tasks to be tracked.
- `stored`: User's relocation tasks still open include director approval, moving company booking, and temporary housing booking.
- Compaction: 8 older messages summarised (3364 → 864 chars)

## Session 3 (next week): wrap-up

<details><summary>Upfront context loaded at session start</summary>

```
<upfront_context>
Preferences: {"response_style": "Short answers in bullet points"}
Open tasks: [{"task": "Chicago to Austin relocation (start date Feb 1, 2027)", "status": "in_progress", "note": "Moving with husband and two children. Reviewing relocation allowance, family benefits, and timeline."}, {"task": "Chicago to Austin relocation (start date Feb 1, 2027): track relocation tasks", "status": "in_progress", "note": "Benefits re-enrollment: moving to a new state is a qualifying life event with a 30-day window to change elections in the Benefits Portal [benefits-guide.md > Enrollment window]. Temporary housing re-verified: up to 30 nights via travel desk [relocation-policy.md > Temporary housing]."}]
Completed tasks: ["Chicago to Austin relocation: benefits re-enrollment, medical plan decision"]
Summary of earlier conversations: **Decisions:** None finalized yet. Priya is planning the move.

**User facts:**
- Priya is relocating from Chicago to the Austin office with her husband and two kids.
- Start date: February 1, 2027.
- Prefers short bullet-point answers.

**Relocation terms:**
- $12,000 taxable lump sum, paid in the first payroll after start date.
- Atlas Movers covers packing, shipping, and 30 days of storage, outside the lump sum.
- Temporary housing: up to 30 nights via travel desk; extensions need HR approval.
- Repayment if leaving voluntarily: 100% within 12 months, 50% at 12–24 months (source citation unverified).

**Open tasks:**
- Get director approval before booking expenses.
- Book Atlas Movers.
- Book temporary housing.
- Re-enroll benefits within 30 days of the move (confirm start of clock with HR).
- Check doctors and pediatrician are in-network in Austin.
Long-term memories:
- User's name is Priya. [memory]
- User is relocating from the Chicago office to the Austin office at the company's request. [memory]
- User is moving with her husband and two children. [memory]
- User's Austin start date is February 1, 2027. [memory]
- User prefers short answers in bullet points. [memory]
- User wants the assistant to track her relocation tasks and would like help with benefits re-enrollment for her family's coverage. [memory]
- User is Priya, relocating from the Chicago office to the Austin office with her husband and two children. [memory]
- User chose the HSA Saver medical plan for her family. [memory]
</upfront_context>
```
</details>

**Priya:** What's my relocation allowance again, and what's still left on my to-do list?

**Atlas:** - **Relocation allowance:** $12,000 lump sum, since you're moving with dependents. It's taxable and paid in your first payroll after the Feb 1, 2027 start. [S1]
- **Repayment:** If you leave voluntarily within 12 months, you repay 100%. From 12 to 24 months, you repay 50%. [S2]
- **Atlas Movers:** Packing, shipping, and up to 30 days of storage are paid by the company and don't count against the $12,000. [S3]
- **Director approval:** Required before booking any expenses. [S4]

**Still open:**
- Get director approval
- Book Atlas Movers
- Book temporary housing (up to 30 nights via travel desk) [relocation-policy.md › Temporary housing]
- Confirm with HR when the 30-day benefits window starts
- Confirm Austin doctors are in-network for HSA Saver
- Decide on the Dependent Care FSA

**Corrections:** Earlier I said I'd saved your decision, but I hadn't called the tool. It's now saved and marked done. I also didn't verify the plan prices or the Dependent Care FSA limit with a search, so please confirm those in the Benefits Portal.

<sub>tools: search_knowledge({"query": "relocation allowance lump sum taxable payroll repayment"}), update_task({"task": "Chicago to Austin relocation: benefits re-enrollment, medica) · sources: [S1] relocation-policy.md › Relocation allowance; [S2] relocation-policy.md › Repayment; [S3] relocation-policy.md › Moving company; [S4] relocation-policy.md › Eligibility · filtered: {"low_relevance": 0, "duplicate": 0, "budget": 4}</sub>

**Priya:** How many moving days do I get and how should I get my laptop shipped?

**Atlas:** - **Moving days:** You get 2 extra paid moving days, since you're relocating at the company's request. Use them within 30 days of the move. [S2]
- **Laptop:** IT ships company laptops and monitors to your new address free of charge. [S1]
- **Action:** Open an IT ticket at least 10 business days before your move date. [S1]
- **Tip:** Your Feb 1, 2027 start means you'd want the ticket in by about mid-January, though the exact move date determines the deadline.

[S1] equipment-and-remote.md › Shipping equipment during a move
[S2] pto-policy.md › Moving days

<sub>tools: search_knowledge({"query": "moving days allowance relocation"}), search_knowledge({"query": "laptop shipping equipment relocation"}) · sources: [S1] relocation-policy.md › Relocation allowance; [S2] pto-policy.md › Moving days; [S3] relocation-policy.md › Repayment; [S4] relocation-policy.md › Moving company; [S1] equipment-and-remote.md › Shipping equipment during a move; [S2] relocation-policy.md › Moving company; [S3] relocation-policy.md › Relocation allowance; [S4] relocation-policy.md › Eligibility · filtered: {"low_relevance": 0, "duplicate": 0, "budget": 5}</sub>

**Priya:** Remind me which medical plan I chose and why.

**Atlas:** - **Plan chosen:** HSA Saver, for family coverage.
- **Why:**
  - Lower premium: $240/mo vs. $520/mo for PPO Plus, about $3,360/yr less.
  - Company adds $1,500/yr to your family HSA.
- **Trade-off:** The family deductible is $3,000. The handbook doesn't list the PPO Plus deductible, so check it in the portal to compare total costs.
- **Still open:** Confirm your Austin doctors and pediatrician are in-network for HSA Saver.

<sub>tools: none (answered from upfront context) · sources: -</sub>

**End of session: memory consolidation**

- `stored`: User chose the HSA Saver medical plan for family coverage over PPO Plus, mainly for its lower premium and the company HSA contribution.
- `stored`: User is relocating with dependents and starts employment on February 1, 2027.
- `stored`: User is relocating to Austin, and still needs to confirm their Austin doctors and pediatrician are in-network for HSA Saver.
- `stored`: User is still deciding whether to enroll in a Dependent Care FSA for daycare costs.
- `stored`: User has not yet obtained director approval, booked Atlas Movers, or booked temporary housing for the relocation.
- `stored`: User plans to request IT shipping for their company laptop to their new address during the move.
- Compaction: 6 older messages summarised (3576 → 947 chars)
