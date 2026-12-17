# Multilingual, Not Multicultural: Uncovering the Cultural Empathy Gap in LLMs through a Comparative Empathetic Dialogue Benchmark

> **IJCNLP-AACL 2025 (Main)** | Official Repository | [Paper (ACL Anthology)](https://aclanthology.org/2025.ijcnlp-long.44/) · [KUNLP Lab mirror](https://github.com/KUNLP/KoED)

**Authors:** Woojin Lee<sup>1,2\*</sup>, Yujin Sim<sup>2\*</sup>, Hongjin Kim<sup>1</sup>, Harksoo Kim<sup>2†</sup>  
\* *Main contributors* | † *Corresponding author* (`nlpdrkim@konkuk.ac.kr`)

<sup>1</sup> Electronics and Telecommunications Research Institute (ETRI), Republic of Korea  
<sup>2</sup> Natural Language Processing Lab, Konkuk University, Republic of Korea

**KoED (Korean Empathetic Dialogues)** is a benchmark for the gap between multilingual capability and
multicultural competence in LLMs. It is not a translation of the English **EmpatheticDialogues (ED)**
dataset but a cultural reconstruction of it: each dialogue is rewritten to follow Korean social norms
and interactional styles, and 80 new dialogues cover the culture-specific emotions *jeong* (정; 情) and
*han* (한; 恨).

Because every KoED dialogue keeps its ED counterpart, the same model can be evaluated on the US-centric
and the Korean version of one conversation. The paper uses this to measure a **cultural empathy gap**:
models recognize emotions less accurately and respond less appropriately on KoED than on ED, and a
Korean-pretrained model closes much of the gap on cultural appropriateness.

## Scope of this repository

- `data/KoED.json`: the benchmark, with the Korean dialogues and their English ED counterparts.
- `koed_eval/`: evaluation code for emotion recognition, two-stage response generation and LLM-as-judge
  scoring, written after publication from the paper's method section and appendix (prompts in Figure 7,
  judge prompt and rubrics in Figures 8-13). It is not the code that produced the paper's numbers; see
  [Differences from the paper](#differences-from-the-paper).

The data has two versions:

- [`v1.0`](https://github.com/10kH/KoED/tree/v1.0): the file as used in the paper (1,360 entries).
- `v1.1` (current): fixes structural and speaker errors found after publication. Recommended for new work;
  results may differ slightly from the paper. See [`CHANGELOG.md`](CHANGELOG.md).

## Layout

```text
KoED/
├── data/
│   └── KoED.json          # 1,358 dialogues (v1.1)
├── koed_eval/             # Evaluation code (python -m koed_eval)
│   ├── __main__.py        #   recognize / generate / judge / report
│   ├── prompts.py         #   prompts and rubrics from the paper's appendix
│   ├── data.py            #   loading, dialogue context, label parsing
│   └── llm.py             #   OpenAI-compatible client
├── CHANGELOG.md
├── LICENSE                # CC BY-NC 4.0
└── requirements.txt
```

## Dataset

Each entry has a conversation id, the situation in both languages, emotion labels and the dialogue:

```json
{
  "conv_id": "hit:46_conv:92",
  "ko_situation": "오늘 내 생일이야. 누가 축하 메시지 보낼 지, 무슨 선물을 받을 지 기대돼.",
  "situation": "Today is my birthday. I can't wait to see who calls me. Or my gifts.",
  "emotion": ["excited", "anticipating"],
  "dialogue": [
    {"utter_idx": 1, "ko_utter": "오늘 내 생일이야! 서른넷 됐어!", "utter": "Today is my birthday! I am 34!", "user_id": 27},
    {"utter_idx": 2, "ko_utter": "생일 축하해!!!! 오늘 뭐 할 거야?", "utter": "Happy Birthday!!!! What are you going to do for it?", "user_id": 11},
    {"utter_idx": 3, "ko_utter": "평일이라 오늘은 조용히 보내고, 주말에 친구들이랑 술자리 가질까 해. 지금은 카톡 축하 메시지만 기다리는 중.", "utter": "Nothing today since its Thursday, hopefully I can bar hop this weekend. Waiting for gifts today.", "user_id": 27}
  ]
}
```

- `emotion` is always a list: a primary and, in most ED-derived dialogues, a supplementary label (1,268 of
  1,278); the 80 handcrafted dialogues carry `["jeong"]` or `["han"]`.
- `utter` is the original English ED utterance. Turns added during the Korean reconstruction have
  `utter: ""`, so a Korean dialogue can be longer than its English counterpart.
- `user_id` is the ED speaker id (integer), `null` in handcrafted dialogues without speaker ids.
  Handcrafted dialogues use `conv_id` values of the form `hit:100000_conv:<n>`.

| Statistic                   | Paper | Released file (v1.1) |
| --------------------------- | ----- | -------------------- |
| Dialogues                   | 1,360 | 1,358 (two one-turn fragments merged back into their dialogue) |
| Emotion categories          | 34    | 34 (32 from ED, plus jeong and han) |
| Dialogues per category      | 40    | about 40 on average (38–42 by original ED label; exactly 40 for 26 of the 32 ED categories and for jeong and han) |
| Unique emotion combinations | 555   | 394 distinct (primary, supplementary) combinations in the ED-derived part |

The paper's count of 555 combinations could not be reproduced from the released file under any count we
tried (stored combinations: 394; unordered: 283; original ED label combined with the annotated labels:
467–487).

### Construction

1. **Translation:** ED was first translated with GPT-4o.
2. **Cultural categorization:** the two main contributors labeled each dialogue `SIMPLY-TRANSFERRED`
   (culturally neutral), `CONTEXT-MODIFIED` (context or norms adapted) or `SAMPLE-REMOVED` (no Korean
   equivalent; excluded).
3. **Reconstruction and annotation:** each annotator reconstructed half of the dialogues and assigned
   primary and supplementary emotion labels; the annotators then cross-checked each other's work and
   resolved disagreements in a joint review.
4. **Handcrafting:** 40 dialogues each for jeong and han, as single-label test cases.

KoED is an **evaluation-only** benchmark with no train/dev/test split.

## Setup

```bash
conda create -n koed python=3.11 -y
conda activate koed
pip install -r requirements.txt
export OPENAI_API_KEY=...   # or the key of whichever endpoint you use
```

## Quick checks

These need no API key:

```bash
python -m compileall -q koed_eval
python -m koed_eval --help
python -m koed_eval generate --help
```

## Evaluation

All commands talk to an **OpenAI-compatible chat endpoint**, so any model can be plugged in with
`--model`, `--base-url` and `--api-key-env`:

| Endpoint | Flags |
| --- | --- |
| OpenAI | `--model gpt-4o` |
| OpenRouter | `--model anthropic/claude-3.5-sonnet --base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY` |
| Local vLLM | `--model <served-model-name> --base-url http://localhost:8000/v1` (start with `vllm serve <hf-model>`) |

**Reasoning models** (OpenAI o-series and GPT-5, Qwen3 thinking, DeepSeek-R1, ...) work without extra flags.
The client detects them on the first call, either because the endpoint rejects `max_tokens`/`temperature`
(it then sends `max_completion_tokens` without temperature) or because hidden reasoning used up the token
limit and the answer came back empty. It then allows `--reasoning-budget` extra tokens (default 4,096) on
top of the output limit, doubling up to 8x when a model still runs out. Two consequences: the visible
answer can exceed 256 tokens, and the paper's temperatures (1 for generation, 0 for the judge) are not
applied when an endpoint does not accept them.

Dataset flags shared by `recognize` and `generate`:

- `--lang ko|en`: KoED, or the parallel English ED conversations.
- `--emotions 32|34`: the 32 shared ED emotions only, or all 34 including the jeong and han dialogues
  and labels (the two conditions of Table 1).
- `--jeong-han un|simple|kr|en`: how jeong and han are described in the emotion list (Section 5.1;
  `simple` is the default, as in the main experiments).
- `--sample N --seed S`: evaluate a random subset.

Outputs are JSONL; a rerun with the same `--out` skips dialogues already in the file.

**1. Emotion recognition** (Section 4.2, Table 1). The model picks the single most representative
emotion; it counts as correct if it matches any gold label.

```bash
python -m koed_eval recognize --lang ko --emotions 34 --model <model> --out runs/recog_ko_34.jsonl
python -m koed_eval recognize --lang en --emotions 34 --model <model> --out runs/recog_en_34.jsonl
```

**2. Empathetic response generation** (Section 4.3). Stage 1 identifies the speaker's emotions, Stage 2
writes the listener's next turn conditioned on them (temperature 1, at most 256 tokens).

```bash
python -m koed_eval generate --lang ko --model <model> --out runs/gen_ko.jsonl
```

**3. LLM-as-judge scoring** on the five 5-point criteria: Explorations (EX), Interpretations (IP),
Emotional Reactions (ER), Evoked Emotion Alignment (EEA) and Cultural Appropriateness (CA, the primary
metric). The paper used GPT-4o as the judge.

```bash
python -m koed_eval judge --generations runs/gen_ko.jsonl --model gpt-4o --out runs/judge_ko.jsonl
```

**4. Summary**

```bash
python -m koed_eval report runs/recog_ko_34.jsonl runs/judge_ko.jsonl
```

### Differences from the paper

The paper specifies the prompts, rubrics, judge and generation settings. Where it is silent, this code
makes the following choices:

- **Dialogue context.** The model sees the dialogue up to the speaker's last turn and writes the next
  listener turn; the original listener turn, when present, is saved as `reference`. On the English side
  only turns with an English utterance are used, which is the original ED conversation.
- **Answer format.** Stage 1 asks for a final `Emotions: ...` (or `Emotion: ...`) line so the labels can be
  parsed; Stage 2 asks for the listener's response only.
- **Judge prompt.** The criterion's definition (Section 4.1) and rubric (Figures 9-13) are placed before the
  dialogue in the Figure 8 template. The judge runs at temperature 0, which the paper does not state.
- **Stage 1 length.** Stage 1 may use up to 1,024 tokens; the 256-token limit applies to the response.

## License and citation

KoED is a derivative of EmpatheticDialogues and is released under the **Creative Commons
Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** license ([`LICENSE`](LICENSE)): share and
adapt it for non-commercial purposes with appropriate credit. The dataset was created by the Natural
Language Processing Laboratory at Konkuk University, which holds all rights to it.

```bibtex
@inproceedings{lee-etal-2025-multilingual,
    title = "Multilingual, Not Multicultural: Uncovering the Cultural Empathy Gap in {LLM}s through a Comparative Empathetic Dialogue Benchmark",
    author = "Lee, Woojin  and
      Sim, Yujin  and
      Kim, Hongjin  and
      Kim, Harksoo",
    booktitle = "Proceedings of the 14th International Joint Conference on Natural Language Processing and the 4th Conference of the {A}sia-Pacific Chapter of the {A}ssociation for {C}omputational {L}inguistics",
    month = dec,
    year = "2025",
    address = "Mumbai, India",
    publisher = "The Asian Federation of Natural Language Processing and The Association for Computational Linguistics",
    url = "https://aclanthology.org/2025.ijcnlp-long.44/",
    doi = "10.18653/v1/2025.ijcnlp-long.44",
    pages = "791--809"
}
```
