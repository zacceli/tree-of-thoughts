## 1. Summary and scorecard

This project investigates the effectiveness of Tree of Thoughts (ToT) in comparison with Input-Output (IO) and Chain of Thought (CoT) prompting on the Game of 24. A scaled-down reproduction of the original experiment conducted by Yao et al. (2023) was implemented using Gemini 3.5 Flash-Lite. A hybrid state evaluation approach was also investigated to determine whether mathematical verification could improve evaluation reliability and reduce API consumption.

**Tree of Thoughts with breadth 2 solved four of nine trials. Chain of Thought solved three.** The difference was one trial across three puzzles, and the outcome varied by seed.

| Claim | Yao et al. (2023) | Main experiment | Assessment |
|---|---|---|---|
| Wider ToT outperforms CoT | 74% vs 4% | 44.44% vs 33.33% | Same direction at a different breadth |
| Increasing breadth improves success | 45% to 74% | 0% to 44.44% | Same direction from 1 to 2 |
| ToT at breadth 1 outperforms CoT | 45% vs 4% | 0% vs 33.33% | Opposite direction |

[Download the code, data and saved responses](experiment.zip) · [View the results chart](success.svg)

## 2. Method explained

### 2.1 Background and Motivation

Large language models (LLMs) are deep learning systems trained on large volumes of text to understand, summarize, translate, and generate human-like language. They generate responses by predicting the next token based on the preceding context and patterns learned during training. Chain of Thought (CoT) prompting can support reasoning by introducing intermediate steps when solving problems. However, a limitation of this approach is that it follows a single reasoning path per attempt, meaning that an incorrect intermediate step can affect the final result.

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

### 2.3 Input-Output Prompting

Input-Output (IO) prompting was used as a baseline in this experiment. The language model is provided with a prompt and instructed to generate a direct answer without explicitly showing intermediate calculations. This allows us to evaluate its performance when intermediate reasoning steps are not requested.

Two prompting techniques were used, namely zero-shot and five-shot prompting. Zero-shot prompting provides the language model with instructions without any solved examples, while five-shot prompting provides five solved examples to give the model additional context on how to approach the problem.

For input `[2, 3, 4, 6]`, a valid direct response is `(3 * 4) + (6 * 2)`.

A limitation of IO prompting is that the absence of intermediate calculations makes it difficult to identify where errors occur during the problem-solving process.

### 2.4 Chain of Thought

Chain of Thought (CoT) prompting extends Input-Output prompting by introducing intermediate reasoning steps into the problem-solving process (Wei et al., 2022). This approach allows the language model to break down a complex problem into smaller, more manageable steps. The result of each intermediate calculation is then used to guide subsequent calculations until a final answer is obtained.

For the same puzzle, the model can show how it obtained both values of 12 before adding them, as in the example above.

However, a limitation of CoT prompting is that it follows a single sequence of reasoning steps per attempt. An incorrect decision at an early stage may influence subsequent calculations and prevent the model from reaching a valid solution.

### 2.5 Tree of Thoughts

Yao et al. (2023) proposed Tree of Thoughts (ToT) to address the limitations of large language models when solving complex reasoning, planning and decision-making problems. ToT addresses the limitations of Chain of Thought by allowing the language model to explore multiple possible reasoning paths towards a solution.

The framework combines language models with classical artificial intelligence search algorithms, such as Breadth-First Search (BFS) and Depth-First Search (DFS). The language model generates and evaluates intermediate states, while the search algorithm determines which reasoning paths should be explored further. Less promising paths can be discarded to reduce computational costs.

In the Game of 24, a thought represents a single arithmetic operation, while a state represents the remaining numbers and the sequence of operations performed to reach that state.

### 2.6 Claims to Reproduce

This project focuses on reproducing selected findings from Table 2 of Yao et al. (2023). The original study reported that Tree of Thoughts achieved a success rate of 74% on the Game of 24, compared with 4% achieved by Chain of Thought prompting. The study also demonstrated that increasing the search breadth from one to five improved the success rate from 45% to 74%.

The objective of this reproduction is to investigate whether similar performance trends can be observed using a different language model, a smaller dataset, and reduced computational resources.

## 3. Implementation

### 3.1 Dataset

We used the [authors’ Game of 24 dataset](https://github.com/princeton-nlp/tree-of-thought-llm/blob/master/src/tot/data/24/24.csv). We selected ranks 901–1000 and sampled from ranks 906–999 after excluding development puzzles and a demonstration.

### 3.2 Search and evaluation

We ran all five methods on the same puzzles and seeds. The diagram shows two branches from a development run. The model gave both pairs the highest score, although only one could reach 24.

![Two branches start from 2, 3, 4 and 6. One reaches 6 and 5/4 and fails. The other reaches 12 and 12 and succeeds.](branches.svg)

### 3.3 Answer validation

After the LLM generates an answer, it is necessary to verify whether the answer satisfies the rules of the Game of 24. We use Python’s regular expression module (re) to extract the numbers from the generated expression. The extracted numbers and the original numbers are sorted and compared to ensure that each number is used exactly once. The Abstract Syntax Tree (ast) module is then used to represent the expression as a tree of nodes. We loop through these nodes to check whether all arithmetic operations are permitted. A recursive function is then used to evaluate the expression and determine whether the result equals 24. The Fraction class from Python’s fractions module is used to prevent floating-point precision errors. Invalid syntax and division by zero are handled using try-except blocks.

Table 1. Examples of valid and invalid expressions for the input numbers [2, 3, 4, 6].

| Generated expression | Result | Validity | Explanation |
|---|---|---|---|
| `(6 + 4 - 2) * 3` | 24 | Valid | All numbers are used exactly once, and the result equals 24. |
| `6 * 4` | 24 | Invalid | Two input numbers are omitted. |
| `6 * 4 + 2 - 2` | 24 | Invalid | The number 2 is repeated, and 3 is omitted. |
| `(6 - 2) * (3 + 4)` | 28 | Invalid | The result does not equal 24. |
| `6 * 4 + 2 ** 3` | 32 | Invalid | Exponentiation is prohibited. |
| `(6 + 4 - 2) * 3)` | — | Invalid | The expression contains a syntax error. |
| `6 / (4 - 2 - 3)` | −6 | Invalid | The result does not equal 24. |

As shown in Table 1, obtaining a result of 24 alone is insufficient. The generated expression must also satisfy all the rules of the game.

3.4 Input-Output Prompting Implementation

We read the input numbers from a CSV file and used Gemini 3.5 Flash-Lite for the main experiment. Five-shot IO used five worked examples adapted from the [authors’ prompts](https://github.com/princeton-nlp/tree-of-thought-llm/blob/master/src/tot/prompts/game24.py). Zero-shot IO omitted these examples. We saved the original responses in JSON files and recorded the last non-empty line, validation result, API time and token count in a CSV file.

### 3.5 Chain of Thought Implementation

For the implementation of Chain of Thought (CoT), the Input-Output (IO) prompt was modified to instruct the language model to solve each puzzle using three intermediate arithmetic steps. The same language model and five example puzzles were used to maintain consistency between both methods. However, each example was extended to include intermediate calculations and the remaining numbers available after each arithmetic operation. The final expression was extracted using the same approach as the IO implementation. To ensure a fair comparison, both methods were evaluated based on the correctness of their final expressions, since CoT explicitly requires the generation of intermediate steps.

### 3.6 Tree of Thoughts Implementation

For the implementation of Tree of Thoughts (ToT), each state was represented as a Python dictionary containing the remaining numbers, the mathematical expressions used to obtain these numbers, the history of arithmetic operations performed, and an evaluation score representing how promising the state was.

At each search level, the remaining numbers in each state were passed to the language model to generate five independent arithmetic operations. The generated operations were then parsed and mathematically verified to ensure that the operands were available, the calculations were correct, and the operations followed the rules of the game. Each valid operation produced a new state, while the original state remained unchanged.

The resulting intermediate states were evaluated by the language model using three labels, namely, "sure," "maybe," and "impossible." These labels were assigned numerical scores of 20, 1, and 0.001, respectively, following the original authors’ implementation. While the original study sampled three judgments per candidate, our implementation evaluated each candidate once to reduce computational costs and API requests.

A breadth-first search (BFS) algorithm with a maximum depth of three was implemented to explore the generated states. At each intermediate level, candidates were ranked according to their evaluation scores, and the highest-scoring b candidates were retained for further exploration. The remaining candidates were discarded. Once a state contained a single number equal to 24, its corresponding mathematical expression was passed to the validation function to ensure that all the original input numbers were used correctly and that the expression satisfied the rules of the game.

Table 2. Main parameters used in the Tree of Thoughts implementation.

| Parameter | Value |
|---|---|
| Language model | Gemini 3.5 Flash-Lite (main) |
| Search algorithm | Breadth-First Search |
| Maximum search depth | 3 |
| Requested thoughts per state | 5 |
| Search breadth (b) | 1 and 2 |
| Evaluations per intermediate candidate | 1 |
| Sure score | 20 |
| Maybe score | 1 |
| Impossible score | 0.001 |
| Arithmetic representation | Python Fraction |
| Target value | 24 |

### 3.7 Implementation Decisions

Due to API limitations and computational costs, Gemini 3.5 Flash-Lite was selected as the language model for the main experiments instead of GPT-4, which was used in the original study. The test dataset was reduced from 100 puzzles to four randomly selected puzzles. The five puzzles used during preliminary testing were excluded from the selection. Puzzle 1000 was also excluded because it appeared in the solved examples provided to the model, which could introduce data leakage.

The search breadth was reduced from five to two, while a search breadth of one was retained for comparison. Each intermediate candidate was evaluated once instead of three times, as performed in the original study. These modifications were made to reduce the number of API requests required.

For the IO and CoT implementations, the final expression was extracted from the last non-empty line of the generated response to maintain a consistent evaluation procedure. Three random seeds (42, 123, and 2026) were selected to account for variations in model responses.

During preliminary experiments, intermediate fractional values were passed to the language model using Python’s Fraction representation. This caused the model to generate arithmetic operations in a format that was incompatible with our parser. To resolve this issue, fractional values were converted into standard mathematical notation before being passed to the model. The prompt was also modified to explicitly request fractions in an a/b format.

**Table 3. Main design differences**

| Parameter | Original study | Our implementation |
|---|---|---|
| Language model | GPT-4 | Gemini 3.5 Flash-Lite |
| Test puzzles | 100 | 3 matched, 4 sampled |
| Search breadth | 1, 5 | 1, 2 |
| Evaluations per candidate | 3 | 1 |
| Maximum search depth | 3 | 3 |
| Solved demonstrations for five-shot methods | 5 | 5 |

### 3.8 Experimental setup

We used seed 5103 to select ranks 960, 930, 954 and 976. The model seeds were 42, 123 and 2026. The main model reached its daily request limit during rank 976. We excluded its three completed baseline runs for that puzzle and tested rank 976 separately with Gemini 3.1 Flash-Lite.

## 4. Experimental results

### 4.1 Evaluation metrics

The primary evaluation metric used in this experiment was the success rate, consistent with the original study. A puzzle was considered successfully solved if the generated mathematical expression produced exactly 24 and used all four input numbers exactly once while following the permitted arithmetic operations.

**Success rate = (valid solutions ÷ completed trials) × 100.** We also recorded request counts, tokens and API time.

### 4.2 Performance comparison

![Main success rates for the five methods](success.svg)

**Table 4. Main results for Gemini 3.5 Flash-Lite**

| Method | Seed 42 | Seed 123 | Seed 2026 | Solved | Success | SD (pp) | Calls | Tokens | Mean API time per trial (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero-shot IO | 0 | 0 | 0 | 0/9 | 0.00% | 0.00 | 9 | 1007 | 1.83 |
| Five-shot IO | 0 | 0 | 0 | 0/9 | 0.00% | 0.00 | 9 | 2480 | 0.92 |
| Five-shot CoT | 1 | 1 | 1 | 3/9 | 33.33% | 0.00 | 9 | 8092 | 2.58 |
| ToT (b = 1) | 0 | 0 | 0 | 0/9 | 0.00% | 0.00 | 117 | 18768 | 20.71 |
| ToT (b = 2) | 0 | 3 | 1 | 4/9 | 44.44% | 50.92 | 180 | 28996 | 22.95 |

The seed columns show the number of puzzles solved. SD is the sample standard deviation of success rates across seeds, in percentage points. API time covers successful requests and excludes deliberate pauses and failed attempts. The table excludes development runs.

ToT with breadth 2 solved four trials, one more than CoT. CoT solved rank 930 with every seed. ToT with breadth 2 solved all three puzzles with seed 123 and only rank 960 with seed 2026. It solved none with seed 42. We did not test the original paper’s breadth of 5.

### 4.3 Comparison with the original study

| Method | Original study, Table 2 | Main experiment |
|---|---:|---:|
| Five-shot IO | 7.3% | 0% |
| Five-shot CoT | 4% | 33.33% |
| ToT (b = 1) | 45% | 0% |
| ToT (b = 2) | — | 44.44% |
| ToT (b = 5) | 74% | — |

The reproduced results differed from those reported in the original study. However, increasing the search breadth improved the observed success rate in both experiments. Direct numerical comparisons are limited by differences in the language model, dataset size, sampling frequency and search breadth.

## 5. Hybrid evaluation

### 5.1 Extension Methodology

During the search for rank 960, the model marked [10, 14] as impossible and the search discarded it. Adding the two numbers gives 24. This example illustrates why we tested a hybrid evaluation method.

To address this limitation, a hybrid evaluation approach was implemented. The language model was retained for evaluating states containing three numbers, while states containing two numbers were evaluated mathematically using Python. The function checks up to six possible arithmetic calculations, including addition, multiplication, subtraction, reverse subtraction, division and reverse division. If any valid calculation produces 24, the state is assigned a score of 20. Otherwise, it is assigned a score of 0.001.

The hybrid approach was expected to improve state evaluation accuracy and reduce computational costs by eliminating the need for additional API requests when evaluating two-number states.

### 5.2 Checking the two-number evaluations

We checked 135 two-number evaluations from the main ToT trials against exact arithmetic. The model correctly identified 5 of 11 solvable cases and 110 of 124 unsolvable cases. It rejected 6 solvable cases and accepted 14 unsolvable cases. Overall agreement was 115/135 (85.19%). These counts include repeated pairs. This check measures how accurately the model scored intermediate states.

### 5.3 Supplementary experiment

We tested rank 976 (1, 3, 7, 10) separately with Gemini 3.1 Flash Lite. Each seed represents one attempt at the same puzzle. We added breadth 3 as an exploratory comparison. The hybrid method uses exact arithmetic to score two-number states and still asks Gemini to propose the final operation.

| Method | Seed 42 | Seed 123 | Seed 2026 | Solved | Success | SD (pp) | Calls | Tokens | Mean API time per trial (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero-shot IO | 0 | 1 | 0 | 1/3 | 33.33% | 57.74 | 3 | 366 | 0.64 |
| Five-shot IO | 0 | 0 | 0 | 0/3 | 0.00% | 0.00 | 3 | 836 | 0.68 |
| Five-shot CoT | 1 | 0 | 1 | 2/3 | 66.67% | 57.74 | 3 | 3155 | 3.09 |
| ToT (b = 1) | 0 | 0 | 0 | 0/3 | 0.00% | 0.00 | 39 | 6298 | 27.22 |
| ToT (b = 2) | 0 | 0 | 0 | 0/3 | 0.00% | 0.00 | 60 | 9737 | 38.41 |
| ToT (b = 3) | 0 | 0 | 0 | 0/3 | 0.00% | 0.00 | 81 | 13165 | 47.31 |
| Hybrid (b = 1) | 0 | 0 | 0 | 0/3 | 0.00% | 0.00 | 24 | 4128 | 12.02 |
| Hybrid (b = 2) | 0 | 0 | 0 | 0/3 | 0.00% | 0.00 | 30 | 5450 | 48.36 |

We kept these results separate because both the model and puzzle changed. A single puzzle cannot establish which breadth works best across the dataset.

## 6. Discussion

Our results differed from those of Yao et al. (2023). API limits and cost influenced our choice of Gemini over GPT-4, our sample size and how often we evaluated each candidate. We cannot isolate the effect of any one of these changes.

Increasing the search breadth from 1 to 2 gave the model more paths to explore. Success rose from 0% to 44.44%, compared with 33.33% for CoT. However, all three CoT successes came from the same puzzle, and three of the four ToT successes came from one seed. These results give limited evidence about how the methods would perform on new puzzles.

Incorrect evaluations sometimes caused the search to discard promising paths. The hybrid method removed this source of error for two-number states. On rank 976 it reduced calls from 39 to 24 at breadth 1 and from 60 to 30 at breadth 2, a **50% reduction at breadth 2**. Neither version solved the puzzle at these breadths. Fewer calls also did not guarantee shorter response times. The model still had to propose useful operations and retain a solvable path earlier in the search.

With additional resources, we would test more puzzles, wider search breadths and repeated evaluations of each candidate using the same model throughout.

## 7. Reproduce it yourself

### 7.1 Installation

Download [experiment.zip](experiment.zip), extract it and open a terminal in the extracted folder. We used Python 3.12.16 and Google GenAI 3.12.0.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt

### 7.2 Offline verification

    python3 -m unittest
    python3 verify_saved.py --complete
    python3 report_results.py

The replay checks 45 main trials and 24 supplementary trials against saved responses. It requires no API key. The final command rebuilds RESULTS.md.

### 7.3 Live experiments

Use a separate extracted copy and rename its results folder to preserve the saved runs. Store your own Gemini key in a private .env file under GEMINI_API_KEY. Keep this file out of Git. Run the commands one at a time.

    python3 run_comparison.py --gemini
    python3 run_supplement.py

The first driver attempts all four puzzles. The published main tables use only the three ranks completed in the original run. The second driver tests rank 976 separately. At 4.3 seconds between requests, the 567 calls in the reported comparisons require roughly 41 minutes of pacing alone. A fresh run may take longer or span daily quota resets.

### 7.4 Code guide

[Validation](validator.py) · [IO](io_baseline.py) · [CoT](cot_baseline.py) · [Tree search](tot.py) · [Hybrid scoring](hybrid.py)

## 8. References and AI use

Wei, J., Wang, X., Schuurmans, D., Bosma, M., Xia, F., Chi, E., Le, Q. V., & Zhou, D. (2022). [Chain-of-thought prompting elicits reasoning in large language models](https://arxiv.org/abs/2201.11903). *Advances in Neural Information Processing Systems, 35*, 24824–24837.

Yao, S., Yu, D., Zhao, J., Shafran, I., Griffiths, T. L., Cao, Y., & Narasimhan, K. (2023). [Tree of thoughts: Deliberate problem solving with large language models](https://arxiv.org/abs/2305.10601v1). *arXiv*. [Code and puzzle data](https://github.com/princeton-nlp/tree-of-thought-llm).

**AI use.** Gemini generated the experimental responses and evaluated intermediate states. ChatGPT assisted with understanding the methods, implementation guidance, debugging, experiment scripts, running and checking trials, drafting and editing the report, and preparing the website.
