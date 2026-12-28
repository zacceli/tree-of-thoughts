## 1. Summary and scorecard

The objective of this experiment was to investigate the effectiveness of Tree of Thoughts (ToT) in comparison with Input-Output (IO) and Chain of Thought (CoT) prompting in the Game of 24. We used GPT-6 Luna to test six approaches on 94 puzzles and repeated the experiment three times.

Zero-shot IO achieved the highest success rate of **76.95%**, while increasing the search breadth of ToT from 1 to 5 improved its success rate from 58.16% to 64.89%.

| Claim tested | Original study or extension | GPT-6 Luna | Outcome |
|---|---|---|---|
| ToT at breadth 5 outperforms CoT | 74% vs 4% | 64.89% vs 70.57% | Not reproduced |
| Increasing breadth from 1 to 5 improves success | 45% to 74% | 58.16% to 64.89% | Partly reproduced |
| ToT at breadth 1 outperforms CoT | 45% vs 4% | 58.16% vs 70.57% | Not reproduced |
| Hybrid evaluation reduces API calls at breadth 5 | Our extension | 60.47% fewer calls | Supported |

[Download code, data and saved responses](experiment.zip) · [View the chart](success.svg)

## 2. Method explained

### 2.1 Background and motivation

Large language models (LLMs) are deep learning systems trained on large volumes of text to understand, summarize, translate, and generate human-like language. They generate responses by predicting the next token based on the preceding context and patterns learned during training. In conventional Chain of Thought prompting, the model is asked to provide intermediate steps. An error in one step can affect subsequent calculations. Although the model may correct itself, the prompt does not explicitly maintain and compare several alternative solutions.

To address this limitation, Yao et al. (2023) introduced Tree of Thoughts (ToT), which allows language models to explore multiple reasoning paths, evaluate intermediate states, and discard less promising alternatives. The objective of this project is to investigate the effectiveness of ToT at different search breadths compared with CoT using the Game of 24.

### 2.2 Game of 24

The Game of 24 is a mathematical puzzle in which four numbers are combined using basic arithmetic operations to obtain a final result of 24. Each number must be used exactly once to form a valid mathematical expression. The only permitted operations are addition (+), subtraction (−), multiplication (×), and division (÷). Parentheses are also permitted to control the order of operations.

For example, given the input numbers [2, 3, 4, 6], a valid solution can be obtained through the following steps.

| Step | Operation | Remaining numbers |
|---|---|---|
| Initial state | — | 2, 3, 4, 6 |
| 1 | 3 × 4 = 12 | 2, 6, 12 |
| 2 | 6 × 2 = 12 | 12, 12 |
| 3 | 12 + 12 = 24 | 24 |

The final expression is **(3 × 4) + (6 × 2) = 24**.

The Game of 24 is suitable for this experiment because it requires arithmetic reasoning, planning, and the exploration of different possible solutions. An incorrect choice of operation at an early stage may prevent the model from reaching a valid solution.

### 2.3 Input-output prompting

Input-Output (IO) prompting was used as a baseline in this experiment. The language model is provided with a prompt and instructed to generate a direct answer without explicitly showing intermediate calculations. This allows us to evaluate its performance when intermediate reasoning steps are not requested.

Two prompting techniques were used, namely zero-shot and five-shot prompting. Zero-shot prompting provides the language model with instructions without any solved examples, while five-shot prompting provides five solved examples to give the model additional context on how to approach the problem.

For input `[2, 3, 4, 6]`, a valid direct response is `(3 * 4) + (6 * 2)`.

A limitation of IO prompting is that the absence of intermediate calculations makes it difficult to identify where errors occur during the problem-solving process.

### 2.4 Chain of Thought

Chain of Thought (CoT) prompting extends Input-Output prompting by introducing intermediate reasoning steps into the problem-solving process (Wei et al., 2022). This approach allows the language model to break down a complex problem into smaller, more manageable steps. The result of each intermediate calculation is then used to guide subsequent calculations until a final answer is obtained.

For the same puzzle, the model can show how it obtained both values of 12 before adding them, as in the example above.

For example, if the model starts by adding 2 and 3, it is left with 4, 5 and 6. It can still calculate 5 × 6 − 4, but the result is 26. A correct intermediate calculation does not guarantee that the remaining numbers can be combined to produce 24.

### 2.5 Tree of Thoughts

Yao et al. (2023) proposed Tree of Thoughts to allow a language model to explore several ways of solving a problem. In the Game of 24, the main question at each stage is whether the remaining numbers can still be combined to obtain 24.

The framework combines language models with classical artificial intelligence search algorithms, such as Breadth-First Search (BFS) and Depth-First Search (DFS). The language model generates and evaluates intermediate states, while the search algorithm determines which reasoning paths should be explored further. Less promising paths can be discarded to reduce computational costs.

A thought represents one arithmetic operation. The state records the remaining numbers and how they were obtained. For instance, multiplying 3 by 4 changes the state from [2, 3, 4, 6] to [2, 6, 12]. We keep the expression (3 × 4) alongside 12 so that the final solution can be written using the original numbers.

The search breadth determines how many states we retain after each level. Suppose the model proposes both 2 + 3 and 3 × 4. If it ranks the first move higher and we keep only one state, we lose the second option. Keeping both allows us to explore [2, 6, 12], where multiplying 2 by 6 gives another 12. Adding the two values gives 24. This is how a wider search can help when the model assigns an incorrect score to a useful move.

### 2.6 Claims to reproduce

This project focuses on reproducing selected findings from Table 2 of Yao et al. (2023). The original study reported that Tree of Thoughts achieved a success rate of 74% on the Game of 24, compared with 4% achieved by Chain of Thought prompting. The study also demonstrated that increasing the search breadth from one to five improved the success rate from 45% to 74%.

The objective of this reproduction is to investigate whether similar performance trends can be observed using a different language model, a smaller dataset, and reduced computational resources.

## 3. Implementation

### 3.1 Dataset

We used the [authors’ Game of 24 dataset](https://github.com/princeton-nlp/tree-of-thought-llm/blob/master/src/tot/data/24/24.csv). From the original 100 puzzles ranked 901–1000, we excluded five used for development (901–905) and one included in the solved examples (1000). This left 94 distinct puzzles, ranks 906–999. We used all 94 in each repetition. We had already tried some of these puzzles during development.

### 3.2 Search and evaluation

Each move combines two available numbers into one. After three moves, only one number remains. The example below illustrates how two legal first moves can lead to different outcomes.

![Starting from 2, 3, 4 and 6, one branch leaves 6 and 5/4 while the other reaches 12 and 12.](branches.svg)

### 3.3 Answer validation

We used Python’s regular expression module to extract the numbers from each expression. We sorted and compared them with the original input to check that each number appeared the required number of times. We then used the Abstract Syntax Tree (AST) module to identify the operations in the expression. After checking that all operations were allowed, we evaluated the expression recursively using fractions to avoid rounding errors. We rejected invalid syntax and division by zero.

Examples of valid and invalid expressions for [2, 3, 4, 6].

| Generated expression | Result | Validity | Explanation |
|---|---|---|---|
| `(6 + 4 - 2) * 3` | 24 | Valid | All numbers are used exactly once, and the result equals 24. |
| `6 * 4` | 24 | Invalid | Two input numbers are omitted. |
| `6 * 4 + 2 - 2` | 24 | Invalid | The number 2 is repeated, and 3 is omitted. |
| `(6 - 2) * (3 + 4)` | 28 | Invalid | The result does not equal 24. |
| `6 * 4 + 2 ** 3` | 32 | Invalid | Exponentiation is prohibited. |
| `(6 + 4 - 2) * 3)` | — | Invalid | The expression contains a syntax error. |
| `6 / (4 - 2 - 3)` | −6 | Invalid | The result does not equal 24. |

An expression such as 6 × 4 gives 24 but fails validation because it leaves out 2 and 3.

### 3.4 Input-output prompting

Zero-shot IO gave GPT-6 Luna the rules and four numbers. Five-shot IO added five solved examples adapted from the [authors’ prompts](https://github.com/princeton-nlp/tree-of-thought-llm/blob/master/src/tot/prompts/game24.py). Both prompts requested only the final expression. We extracted the last non-empty line of each completed response.

### 3.5 Chain of Thought

We used the same five example puzzles and added the calculations and remaining numbers after each move. We asked for three arithmetic steps followed by a final expression. As with IO, we scored only the last non-empty line. A correct final answer did not establish that every intermediate step was correct.

### 3.6 Tree of Thoughts

For the implementation of ToT, we represented each state as a Python dictionary containing the remaining numbers, their corresponding expressions, the steps taken and the evaluation score. We asked GPT-6 Luna to propose up to five independent arithmetic operations that could lead to 24. We checked each operation before creating a new state.

We implemented breadth-limited breadth-first search (BFS) with a maximum depth of three. After the first and second operations, we evaluated each candidate once. We assigned scores of 20, 1 and 0.001 to “sure”, “maybe” and “impossible”, respectively. We retained up to the highest-scoring *b* states across all paths. After the third operation, we passed any expression that produced 24 to the validator.

### 3.7 Differences from the original study

| Setting | Yao et al. (2023) | Our experiment |
|---|---|---|
| Model | GPT-4 | GPT-6 Luna |
| Puzzles | 100 | 94 |
| Search breadth | 1 and 5 | 1 and 5 |
| Search depth | 3 | 3 |
| Judgments per intermediate candidate in standard ToT | 3 | 1 |
| IO and CoT attempts per puzzle | 10 | 3 |

We reduced the number of evaluations and repetitions to limit API costs. We used the same search breadths as the original study.

### 3.8 Experimental setup

We ran each of the six methods on the same 94 puzzles three times, giving 1,692 trials. We used a random seed of 5103 to shuffle the puzzle order once. We did not set a model sampling seed. The three repetitions measure variation between runs, but they do not meet the requirement for three specified random seeds.

| Parameter | Setting |
|---|---|
| Output limit | 1,024 tokens per request |
| Reasoning effort | Disabled for move generation, default for other requests |
| Proposed operations | Up to five per state |
| Solved examples | Zero for zero-shot IO, five for five-shot IO and CoT |
| State scores | Sure = 20, maybe = 1, impossible = 0.001 |

### 3.9 Implementation decisions

The following decisions specify how we handled cases that can affect the results.

1. [Repeated numbers](https://github.com/zacceli/tree-of-thoughts/blob/main/luna_tot.py#L47-L103). We removed each operand and its corresponding expression by position. This allowed us to distinguish two occurrences of the same value.
2. [Equal scores and unexpected labels](https://github.com/zacceli/tree-of-thoughts/blob/main/luna_tot.py#L104-L141). We assigned unexpected labels the same score as “maybe”. Candidates with equal scores retained their original order.
3. [Output limit and reasoning effort](https://github.com/zacceli/tree-of-thoughts/blob/main/luna_client.py#L10-L21). During development, some requests reached the limit before returning a move. We disabled extra reasoning for move generation in all three reported runs.
4. [Incomplete responses](https://github.com/zacceli/tree-of-thoughts/blob/main/run_luna.py#L75-L86). We treated incomplete responses as empty. A search could still succeed through another branch. A trial without a valid final answer counted as a failure.
5. [Final validation](https://github.com/zacceli/tree-of-thoughts/blob/main/luna_tot.py#L143-L176). We checked all completed candidates for a valid solution before returning failure.

## 4. Experimental results

### 4.1 Scoring

Success rate equals the number of valid final expressions divided by all trials for a method, multiplied by 100. Missing answers counted as failures. The 282 trials per method represent three attempts on each of 94 puzzles.

### 4.2 Performance across three passes

![Zero-shot IO led at 76.95%, followed by five-shot IO and CoT. Standard ToT reached 64.89% at breadth 5.](success.svg)

| Method | Pass 1 | Pass 2 | Pass 3 | Solved / 282 | Success | SD (pp) | Calls | Est. USD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero-shot IO | 69 | 72 | 76 | 217 | 76.95% | 3.74 | 282 | 0.0679 |
| Five-shot IO | 68 | 66 | 74 | 208 | 73.76% | 4.43 | 282 | 0.0692 |
| Five-shot CoT | 62 | 70 | 67 | 199 | 70.57% | 4.30 | 282 | 0.1054 |
| ToT (b = 1) | 50 | 67 | 47 | 164 | 58.16% | 11.47 | 3611 | 0.3804 |
| ToT (b = 5) | 61 | 58 | 64 | 183 | 64.89% | 3.19 | 11375 | 0.7937 |
| Hybrid ToT (b = 5) | 55 | 55 | 60 | 170 | 60.28% | 3.07 | 4497 | 0.4019 |

Zero-shot IO solved the most puzzles in all three repetitions. Each pass column shows the number solved out of 94. The overall success rate is the mean of the three pass rates. SD is the sample standard deviation of the three pass success rates, in percentage points. We calculated differences before rounding. The 20,329 requests used 2,945,723 input and 3,047,937 output tokens. At the [standard GPT-6 Luna rates](https://developers.openai.com/api/docs/models/gpt-6-luna) of $0.10 and $0.50 per million tokens respectively, the three passes cost an estimated **$1.82**. This excludes development runs.

### 4.3 Comparison with the original study

| Method | Original Table 2 | Our results |
|---|---:|---:|
| Five-shot IO | 7.3% | 73.76% |
| Five-shot CoT | 4% | 70.57% |
| ToT (b = 1) | 45% | 58.16% |
| ToT (b = 5) | 74% | 64.89% |

Increasing the search breadth improved the overall success rate of ToT by 6.74 percentage points. However, in the second repetition, ToT solved 67 puzzles at breadth 1 and 58 at breadth 5. The improvement was therefore inconsistent across repetitions.

### 4.4 Completion rates for IO and CoT

| Method | Returned answer | Completion | Correct among returned answers |
|---|---:|---:|---:|
| Zero-shot IO | 236/282 | 83.69% | 217/236 (91.95%) |
| Five-shot IO | 233/282 | 82.62% | 208/233 (89.27%) |
| Five-shot CoT | 204/282 | 72.34% | 199/204 (97.55%) |

All 46 missing zero-shot, 49 missing five-shot IO and 78 missing CoT answers came from incomplete requests that reached 1,024 output tokens. On the 189 puzzle and pass combinations where both zero-shot IO and CoT returned answers, CoT solved 184 and zero-shot solved 176. This subset excludes trials where either method failed to finish. Search methods return an expression only after validation, so their return rates have a different meaning.

### 4.5 Analysis of failed searches

We replayed failed trials and checked which intermediate states could still reach 24 using exact arithmetic. We counted the first stage at which no solvable path remained. This diagnostic did not influence the original search.

| First point of failure | ToT (b = 1) | ToT (b = 5) | Hybrid (b = 5) |
|---|---:|---:|---:|
| No solvable first move among valid proposals | 62 | 53 | 65 |
| Selection removed all solvable openings | 6 | 0 | 0 |
| No solvable pair among second moves | 43 | 43 | 43 |
| Selection removed all solvable pairs | 4 | 0 | 0 |
| Final move missed | 3 | 3 | 4 |
| **Total failures** | **118** | **99** | **112** |

## 5. Hybrid evaluation

### 5.1 Method and expectation

During the implementation of ToT, we observed that a pair of numbers could be checked directly using basic arithmetic. We therefore expected a hybrid evaluation method to reduce the number of API calls and prevent incorrect evaluations at this stage.

We retained GPT-6 Luna for proposing operations and evaluating states containing three numbers. When two numbers remained, we used [a Python function](https://github.com/zacceli/tree-of-thoughts/blob/main/hybrid.py#L3-L17) to check addition, multiplication, subtraction and division. We checked both orders for subtraction and division and excluded division by zero. We assigned a score of 20 if any operation produced 24 and 0.001 otherwise. We excluded the “maybe” label because every possible operation could be checked directly.

### 5.2 Cost and accuracy

Hybrid evaluation reduced the number of API calls from 11,375 to 4,497, a reduction of **60.47%**. The estimated cost decreased from $0.79 to $0.40. However, the hybrid method solved 170 of the 282 trials, compared with 183 for standard ToT at breadth 5. This represents a decrease of 4.61 percentage points in the success rate.

## 6. Discussion

Increasing the search breadth from 1 to 5 improved the success rate of Tree of Thoughts (ToT) from 58.16% to 64.89%. However, ToT still fell short of Chain of Thought (CoT), which solved 70.57% of trials. In 96 of the 99 failed trials at breadth 5, the model missed a useful first or second move. A wider search could only help when at least one of the proposed moves left a path to 24.

For example, on the first pass of puzzle 917, the model proposed five legal moves using 2, 4, 8 and 9. None could lead to 24. One opening it missed was 9 − 2 = 7, which would have allowed (7 − 4) × 8 = 24.

Zero-shot prompting achieved the highest overall success rate at 76.95%. However, in the 189 trials where both zero-shot IO and CoT returned answers, CoT solved 184 and zero-shot solved 176. CoT reached the 1,024-token limit without returning an answer more often than zero-shot did (78 trials compared with 46). This difference in completion rates helps explain why zero-shot led overall.

The reasoning capabilities of modern LLMs may reduce the benefit of external search in some arithmetic problems. However, we tested only GPT-6 Luna. We cannot conclude that changes in model capabilities since the original study explain the performance of zero-shot prompting.

Hybrid evaluation reduced API calls by 60.47% compared with standard ToT at breadth 5, but its success rate was 4.61 percentage points lower. In 108 of the 112 failed hybrid trials, the search had already lost every path to 24 before the two-number check could help. Because the two methods generated their own moves, we could not isolate the effect of the scoring rule.

One difficulty was obtaining useful operations within the output limit. We disabled extra reasoning for move generation while retaining the default setting for the other requests. We also evaluated each intermediate candidate once, compared with three evaluations in the original study. These differences, together with the change from GPT-4 to GPT-6 Luna, make it difficult to isolate the cause of the difference in performance.

The three repetitions cost approximately $1.82 in API usage. In future work, we would compare the methods using the same reasoning settings, increase the output limit and evaluate the same proposed moves using both scoring methods. This would help determine how much each change affects the results.

## 7. Reproduce it yourself

### 7.1 Offline replay

Extract [experiment.zip](experiment.zip) and open a terminal in its root folder. We used Python 3.12. The following commands replay the saved responses without an API key or new charges.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    python3 -m unittest
    python3 replay_luna.py
    python3 summarize_luna.py
    python3 audit_fixed.py
    python3 make_figures.py

The replay checks prompts, answers, calls and scores for all 1,692 trials. The summary writes `results/luna94_fixed/RESULTS.md`. The audit counts where failed search paths became unsolvable.

### 7.2 Optional live run

A fresh run uses paid API credits. On macOS or Linux, use a separate extracted copy and store your OpenAI API key privately in `.env` as `OPENAI_API_KEY`. Rename the saved results directory before starting.

    mv results/luna94_fixed results/saved_reference
    python3 run_luna.py --live

The three passes took about 15 minutes with parallel requests. Runtime and cost depend on the account limits and responses. A new run can produce different answers.

### 7.3 Code guide

The archive contains `luna_client.py` for API settings, `luna_io_baseline.py` and `luna_cot_baseline.py` for prompting, `luna_tot.py` for the move proposal prompt and search, `hybrid.py` for exact scoring and `validator.py` for final validation.

## 8. References and AI use

Wei, J., Wang, X., Schuurmans, D., Bosma, M., Xia, F., Chi, E., Le, Q. V., & Zhou, D. (2022). [Chain-of-thought prompting elicits reasoning in large language models](https://arxiv.org/abs/2201.11903). *Advances in Neural Information Processing Systems, 35*, 24824–24837.

Yao, S., Yu, D., Zhao, J., Shafran, I., Griffiths, T. L., Cao, Y., & Narasimhan, K. (2023). [Tree of thoughts: Deliberate problem solving with large language models](https://arxiv.org/abs/2305.10601v1). *arXiv*. [Code and puzzle data](https://github.com/princeton-nlp/tree-of-thought-llm).

OpenAI. (2026). *ChatGPT* [Large language model]. https://chatgpt.com/

OpenAI. (2026). *GPT-6 Luna* [Large language model]. https://developers.openai.com/api/docs/models/gpt-6-luna

### AI Use Declaration

ChatGPT was used to facilitate understanding of the original paper, provide implementation guidance, assist with debugging, and improve the clarity of the report. The core algorithms were implemented by the author. ChatGPT also assisted with API integration, experiment automation, result verification and website preparation. OpenAI’s GPT-6 Luna was used as the language model for conducting the experiments.

Specifically, ChatGPT generated the OpenAI client and scripts for running experiments, verifying results and producing figures. It also helped adapt the solvers, analyse the results and draft sections of the report.
