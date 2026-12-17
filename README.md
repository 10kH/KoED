# Multilingual, Not Multicultural: Uncovering the Cultural Empathy Gap in LLMs through a Comparative Empathetic Dialogue Benchmark (IJCNLP-AACL 2025 Main)

[Paper (ACL Anthology)](https://aclanthology.org/2025.ijcnlp-long.44/) · [Official Repository of KUNLP Lab.](https://github.com/KUNLP/KoED)

**Authors:** Woojin Lee¹²\*, Yujin Sim²\*, Hongjin Kim¹, Harksoo Kim²†  
\* *Main contributors* | † *Corresponding author*

¹Electronics and Telecommunications Research Institute (ETRI), Republic of Korea  
²Konkuk University NLP Lab, Republic of Korea

This repository contains the official dataset for **KoED (Korean Empathetic Dialogues)**, a benchmark designed to investigate the gap between multilingual capabilities and multicultural competence in Large Language Models (LLMs).

## 1. Introduction: The Cultural Empathy Gap

While LLMs are increasingly multilingual, it remains unclear if they are truly multicultural. This project challenges the assumption that linguistic fluency equates to cultural understanding. We introduce KoED to provide a controlled environment for empirically measuring what we term the **"cultural empathy gap"**: the systematic performance degradation of LLMs when moving from a familiar (US-centric) cultural context to a novel one (Korean).

KoED is not a direct translation of the English **EmpatheticDialogues (ED)** dataset. Instead, it is a meticulous **cultural reconstruction**, designed to test for genuine cultural reasoning beyond surface-level language processing.

## 2. Dataset Description

KoED provides a parallel corpus for cross-cultural evaluation. Each entry includes a situation, a culturally reconstructed Korean dialogue, its English counterpart, and multi-label emotion annotations.

### Key Features

-   **Cultural Reconstruction**: Dialogues are not just translated but adapted to reflect authentic Korean social norms, interactional styles, and cultural scripts.
-   **Emotional Granularity**: A multi-label annotation scheme captures the complex, mixed feelings of real-world conversations, resulting in 555 unique emotion combinations as reported in the paper (see [Dataset Statistics](#dataset-statistics) for the counts in the released file).
-   **Parallel Structure**: The direct parallel to the ED dataset allows for controlled experiments that isolate the impact of cultural context.
-   **Culture-Specific Concepts**: Includes handcrafted dialogues for key cultural concepts like 'jeong' (정; 情) and 'han' (한; 恨) that lack direct English equivalents.

### Data Format

Each entry consists of a conversation ID, situation, emotion labels, and the dialogue itself.

```json
{
  "conv_id": "hit:46_conv:92",
  "ko_situation": "오늘 내 생일이야. 누가 축하 메시지 보낼 지, 무슨 선물을 받을 지 기대돼.",
  "situation": "Today is my birthday. I can't wait to see who calls me. Or my gifts.",
  "emotion": [
    "excited",
    "anticipating"
  ],
  "dialogue": [
    {
      "utter_idx": 1,
      "ko_utter": "오늘 내 생일이야! 서른넷 됐어!",
      "utter": "Today is my birthday! I am 34!",
      "user_id": 27
    },
    {
      "utter_idx": 2,
      "ko_utter": "생일 축하해!!!! 오늘 뭐 할 거야?",
      "utter": "Happy Birthday!!!! What are you going to do for it?",
      "user_id": 11
    },
    {
      "utter_idx": 3,
      "ko_utter": "평일이라 오늘은 조용히 보내고, 주말에 친구들이랑 술자리 가질까 해. 지금은 카톡 축하 메시지만 기다리는 중.",
      "utter": "Nothing today since its Thursday, hopefully I can bar hop this weekend. Waiting for gifts today.",
      "user_id": 27
    },
    {
      "utter_idx": 4,
      "ko_utter": "아, 그렇구나. 생일을 2번 즐길 수 있네! 그럼 지금 카톡 알림음 들릴 때마다 설레겠다.ㅎㅎ 그나저나 아침에 미역국은 먹었어?",
      "utter": "I hope you get lots and lots!",
      "user_id": 11
    },
    {
      "utter_idx": 5,
      "ko_utter": "아직인데, 오늘 이따 회사 구내식당에서 마침 미역국이 나오더라고.",
      "utter": "me too. I love goodies.",
      "user_id": 27
    },
    {
      "utter_idx": 6,
      "ko_utter": "회사에서 챙겨주는 것 같네! 기분 좋겠다. 다시 한 번 축하하고 생일 잘 보내~",
      "utter": "That's great! Looks like your company is taking care of you. Happy birthday again!",
      "user_id": 11
    }
  ]
}
```

#### Field notes (v1.1)

- `emotion` is always a list. ED-derived dialogues carry a primary and, in most cases, a supplementary label (1,268 of 1,278); the 80 handcrafted dialogues carry a single label, `["jeong"]` or `["han"]`.
- Each turn has `utter_idx` (1..n), `ko_utter`, `utter` and `user_id`.
- `utter` is the original English ED utterance. Turns that were added during the Korean reconstruction have no English counterpart, so their `utter` is `""`; the Korean dialogue can therefore be longer than the English one.
- `utter` and `situation` use plain commas; the `_comma_` placeholder of the ED CSV files is decoded.
- `user_id` is the ED speaker id (integer). It is `null` in handcrafted dialogues that have no speaker ids.
- Handcrafted dialogues use `conv_id` values of the form `hit:100000_conv:<n>`.

### Dataset Statistics

| Statistic                   | Paper | Released file (v1.1) |
| --------------------------- | ----- | -------------------- |
| Total Dialogues             | 1,360 | 1,358 (two one-turn fragments merged back into their dialogue; see [CHANGELOG](CHANGELOG.md)) |
| Emotion Categories          | 34    | 34 |
| Dialogues per Category      | 40    | about 40 on average (38–42 by original ED label; exactly 40 for 26 of the 32 ED categories and for jeong and han) |
| Unique Emotion Combinations | 555   | 394 distinct (primary, supplementary) label combinations in the ED-derived part |

The paper's figure of 555 unique combinations could not be reproduced from the released file under any of the counts we tried (stored label combinations: 394; unordered: 283; original ED label combined with the annotated labels: 467–487).

The file as used in the paper is available at tag [`v1.0`](https://github.com/10kH/KoED/tree/v1.0). `v1.1` and later fix structural and speaker errors found after publication (see [CHANGELOG](CHANGELOG.md)) and are recommended for new work; results on `v1.1` may differ slightly from the paper.

## 3. Dataset Construction Pipeline

Our construction process was designed for maximum methodological rigor, inspired by the cultural adaptation paradigm from KoBBQ (Jin et al., 2024). The pipeline was meticulously executed by the first authors of the paper.

1.  **Initial Translation**: The ED dataset was first translated using GPT-4o.
2.  **Cultural Categorization**: Two expert annotators (the first authors) categorized each dialogue as:
    -   `SIMPLY-TRANSFERRED`: Culturally neutral and directly transferable.
    -   `CONTEXT-MODIFIED`: Requiring adaptation of the context, situation, or social norms.
    -   `SAMPLE-REMOVED`: Deeply rooted in US-specific culture with no Korean equivalent.
3.  **Reconstruction & Annotation**: A rigorous, three-stage process was performed by the authors for all included dialogues:
    -   **Stage 1 (Independent Work)**: Each author independently reconstructed half of the dialogues and simultaneously performed multi-label emotion annotation.
    -   **Stage 2 (Cross-Check)**: The authors cross-validated each other's reconstructions and annotations.
    -   **Stage 3 (Joint Review)**: Disagreements were resolved in a joint session to reach a final consensus.
4.  **Handcrafting**: 80 new dialogues for 'jeong' and 'han' were handcrafted to serve as unambiguous, single-label test cases for culture-specific concepts.

## 4. How to Use this Benchmark

KoED is designed as a benchmark **solely for evaluation**, not for model training. It encourages a standardized, zero-shot evaluation setting.

-   **Probing the Cultural Empathy Gap**: Compare a model's performance on the original ED dataset vs. the KoED dataset.
-   **Evaluating Data Provenance Effect**: Compare the performance of Western-centric models (e.g., Llama) vs. Korean-specialized models (e.g., EXAONE).
-   **Testing Cultural Knowledge**: Evaluate a model's ability to recognize and respond to culturally-specific concepts like 'jeong' and 'han'.

## 5. Evaluation Framework

We propose a holistic evaluation framework with five key metrics. The full rubrics are provided in the paper's appendix.

-   **Explorations (EX)**: How deeply the model explores the user's situation and emotions.
-   **Interpretations (IP)**: How accurately the model understands and interprets the user's emotions.
-   **Emotional Reactions (ER)**: How appropriate the model's emotional reaction is.
-   **Evoked Emotion Alignment (EEA)**: How similar the model's response is to a typical human response.
-   **Cultural Appropriateness (CA)**: (Our primary metric) How well the model reflects the target culture's norms and linguistic precision.

## 6. Authors and Contact

This research was conducted as a collaboration between ETRI and Konkuk University NLP Lab.

**Main Contributors:**
- Woojin Lee (ETRI, Konkuk University) - writerwoody@etri.re.kr
- Yujin Sim (Konkuk University) - simuzin@konkuk.ac.kr

**Additional Authors:**
- Hongjin Kim (ETRI) - drjin@etri.re.kr
- Harksoo Kim (Konkuk University) - nlpdrkim@konkuk.ac.kr *[Corresponding Author]*

For questions about the dataset or collaboration opportunities, please contact the corresponding author or the main contributors.

## 7. License

**IMPORTANT:** The KoED dataset is a derivative work of the EmpatheticDialogues (ED) dataset. As such, it inherits its license. KoED is provided under the **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0) license**.

-   You are free to share and adapt the material for **non-commercial** purposes.
-   You must give appropriate credit (e.g., cite our paper).

This dataset was created by the Natural Language Processing Laboratory at Konkuk University, and all rights belong to it.

The full license text is in [`LICENSE`](LICENSE).

## 8. Citation

If you use KoED in your research, please cite our paper:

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
