# Memory & retrieval metrics

## 1. Retrieval accuracy (15 labelled queries, 15 chunks)

| Method | hit@1 | hit@3 | MRR |
|---|---|---|---|
| vector_only | 0.867 | 1.0 | 0.933 |
| keyword_only | 0.8 | 0.867 | 0.847 |
| hybrid_rrf | 0.867 | 1.0 | 0.922 |

## 2. Context relevance
LLM-judged precision of the chunks returned by the hybrid pipeline: **44%** (25 chunks).

## 3. Memory quality

- Facts in long-term memory: 17
- Expected facts recalled: **8/8**
- Near-duplicate pairs (cosine ≥ 0.85) remaining: 0

| Expected fact | Best recalled memory | Score | Match |
|---|---|---|---|
| Priya is relocating from Chicago to Austin | User is Priya, relocating from the Chicago office to the Austin office with her husband and two children. | 0.789 | ✅ |
| moving with husband and two children | User is moving with her husband and two children. | 0.649 | ✅ |
| start date February 1, 2027 | User's Austin start date is February 1, 2027. | 0.728 | ✅ |
| prefers short bullet-point answers | User prefers short answers in bullet points. | 0.901 | ✅ |
| chose the HSA Saver medical plan | User chose the HSA Saver medical plan for her family. | 0.843 | ✅ |
| needs daycare / dependent care | User is still deciding whether to enroll in a Dependent Care FSA for daycare costs. | 0.555 | ✅ |
| needs in-network doctors in Texas | User is relocating to Austin, and still needs to confirm their Austin doctors and pediatrician are in-network for HSA Saver. | 0.595 | ✅ |
| wants relocation tasks tracked | User's relocation tasks still open include director approval, moving company booking, and temporary housing booking. | 0.642 | ✅ |

## 4. Response consistency (same question in two fresh sessions)

Consistent: **4/4** · correct answers: **8/8**

| Question | Truth | A correct | B correct | Consistent |
|---|---|---|---|---|
| What is my relocation allowance? | $12,000 | True | True | True |
| Which medical plan did I choose? | HSA Saver | True | True | True |
| When do I start in Austin? | February 1, 2027 | True | True | True |
| How many extra moving days do I get? | 2 | True | True | True |
