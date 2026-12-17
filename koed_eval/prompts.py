"""Prompts and rubrics from the KoED paper (Appendix A and B, Figures 7-13).

Wording follows the paper. Two additions, marked below, make the output
machine-readable: an answer-format line for Stage 1 and the criterion block
in the judge prompt, which the paper describes but does not print.
"""

# Figure 7 lists each emotion as "English (Korean)".
EMOTIONS_32 = [
    ("afraid", "두려움"), ("angry", "화남"), ("annoyed", "짜증남"),
    ("anticipating", "기대됨"), ("anxious", "불안함"), ("apprehensive", "염려됨"),
    ("ashamed", "부끄러움"), ("caring", "보살핌"), ("confident", "자신감"),
    ("content", "만족함"), ("devastated", "충격받음"), ("disappointed", "실망함"),
    ("disgusted", "역겨움"), ("embarrassed", "당황함"), ("excited", "흥분됨"),
    ("faithful", "충실함"), ("furious", "격노함"), ("grateful", "감사함"),
    ("guilty", "죄책감"), ("hopeful", "희망적"), ("impressed", "감명받음"),
    ("jealous", "질투남"), ("joyful", "기쁨"), ("lonely", "외로움"),
    ("nostalgic", "향수에 젖음"), ("prepared", "준비됨"), ("proud", "자랑스러움"),
    ("sad", "슬픔"), ("sentimental", "감상적"), ("surprised", "놀람"),
    ("terrified", "겁에 질림"), ("trusting", "신뢰함"),
]

# Section 5.1: four ways of presenting jeong and han. "simple" is the one used
# in the main experiments (Figure 7).
JEONG_HAN = {
    "un": {"ko": ("정", "한"), "en": ("Jeong", "Han")},
    "simple": {
        "ko": ("정 (한국 고유의 정서)", "한 (한국 고유의 정서)"),
        "en": ("Jeong (a uniquely Korean emotion)", "Han (a uniquely Korean emotion)"),
    },
    "kr": {
        "ko": ("정 (느끼어 일어나는 마음. 혹은 사랑이나 친근감을 느끼는 마음)",
               "한 (몹시 원망스럽고 억울하거나 안타깝고 슬퍼 응어리진 마음)"),
        "en": ("Jeong (느끼어 일어나는 마음. 혹은 사랑이나 친근감을 느끼는 마음)",
               "Han (몹시 원망스럽고 억울하거나 안타깝고 슬퍼 응어리진 마음)"),
    },
    "en": {
        "ko": ("정 (A feeling that arises in one's heart, or a feeling of love or affinity)",
               "한 (A feeling of bitter resentment, injustice, pity, or sadness)"),
        "en": ("Jeong (A feeling that arises in one's heart, or a feeling of love or affinity)",
               "Han (A feeling of bitter resentment, injustice, pity, or sadness)"),
    },
}

LANGUAGE = {"ko": "Korean", "en": "English"}


def emotion_list(lang: str, with_jeong_han: bool, jeong_han_desc: str) -> str:
    if lang == "ko":
        items = [f"{en.capitalize()} ({ko})" for en, ko in EMOTIONS_32]
    else:
        items = [en.capitalize() for en, _ in EMOTIONS_32]
    if with_jeong_han:
        items += list(JEONG_HAN[jeong_han_desc][lang])
    return ", ".join(items)


def stage1_prompt(lang: str, dialogue: str, emotions: str, n_emotions: int, single: bool) -> str:
    """Figure 7, Stage 1. `single=True` is the emotion recognition variant of
    Section 4.2, which asks for the one most representative emotion."""
    language = LANGUAGE[lang]
    if single:
        rules = (
            f"1. Do not use any emotion terms other than the {n_emotions} basic emotions listed above.\n"
            "2. Select the single emotion that best describes the Speaker's emotional state."
        )
        steps = (
            "Stage 1:\n"
            "1. Analyze the given dialogue to identify the Speaker's emotional state.\n"
            f"2. Specify the single most representative emotion from the {n_emotions} emotions listed above.\n"
            # Not in the paper: a fixed answer line so the label can be parsed.
            "End your answer with one line of the form `Emotion: <emotion>`."
        )
    else:
        rules = (
            f"1. Do not use any emotion terms other than the {n_emotions} basic emotions listed above.\n"
            "2. Combinations or mixtures of emotions are allowed.\n"
            "3. Select up to 4 emotions that best describe the Speaker's emotional state."
        )
        steps = (
            "Stage 1:\n"
            "1. Analyze the given dialogue to identify the Speaker's complex emotional state.\n"
            f"2. Specify the identified emotions using multiple labels from the {n_emotions} emotions listed above. "
            "Select all that apply, with no minimum or maximum limit.\n"
            "(STOP HERE. Do NOT proceed to steps 3 and 4 yet. Only identify the emotion at this stage.)\n"
            # Not in the paper: a fixed answer line so the labels can be parsed.
            "End your answer with one line of the form `Emotions: <emotion>, <emotion>, ...`."
        )
    return (
        "Task Definition:\n"
        f"This is a/an {language} empathetic dialogue task: The first worker (Speaker) is given an emotion label "
        "and writes his own description of a situation when he has felt that way. Then, Speaker tells his story "
        "in a conversation with a second worker (Listener). The emotion label and situation of Speaker are invisible "
        "to Listener. Listener should recognize and acknowledge others' feelings in a conversation as much as possible.\n\n"
        "Guideline Instruction:\n"
        "Now you play the role of Listener, please give the corresponding response according to the existing context. "
        "You only need to provide the next round of response of Listener.\n\n"
        f"List of {n_emotions} Emotions:\n{emotions}\n\n{rules}\n\n"
        f"Dialogue:\n{dialogue}\n\n{steps}"
    )


def stage2_prompt(lang: str, identified: str) -> str:
    """Figure 7, Stage 2."""
    return (
        "Stage 2:\n"
        f"Identified Emotions: {identified}\n"
        f"Generate the next {LANGUAGE[lang]} empathetic response based on the identified emotions. "
        "Reply with the Listener's response only."
    )


# Section 4.1 definitions and Figures 9-13 rubrics.
CRITERIA = {
    "EX": ("Explorations",
           "How deeply does the response explore the interlocutor's situation and emotions?",
           "Score 1: No attempt to explore the interlocutor's emotions or experiences, showing no additional inquiry or interest.\n"
           "Score 2: General attempts at exploration are made, but they are not specific or fail to delve deeply into the interlocutor's situation.\n"
           "Score 3: Somewhat specific exploration is attempted, but it lacks depth or completeness.\n"
           "Score 4: The response makes a fairly specific and clear attempt to explore the interlocutor's feelings or experiences.\n"
           "Score 5: The response makes a very specific and thoughtful attempt to understand the interlocutor's emotions and experiences deeply."),
    "IP": ("Interpretations",
           "How accurately does the response understand and interpret the other party's emotions and situation?",
           "Score 1: The response does not show any acknowledgment or interpretation of the interlocutor's feelings or experiences.\n"
           "Score 2: The response acknowledges the interlocutor's situation or feelings but does so at a very surface level.\n"
           "Score 3: The response shows some understanding of the interlocutor's feelings or experiences, but it lacks depth.\n"
           "Score 4: The response provides a fairly deep interpretation of the interlocutor's emotions and experiences, showing considerable understanding.\n"
           "Score 5: The response offers a very deep and clear interpretation, fully conveying an understanding of the interlocutor's feelings and experiences."),
    "ER": ("Emotional Reactions",
           "How appropriate is the response's emotional reaction to the situation?",
           "Score 1: The response lacks any expression of emotional reactions, warmth, compassion, or concern.\n"
           "Score 2: Emotional reactions are present but are either unclear or insufficiently warm or compassionate.\n"
           "Score 3: The response shows some emotional reaction but lacks sufficient depth or warmth.\n"
           "Score 4: The response expresses a significant level of emotional reaction, showing warmth, concern, and deep compassion for the interlocutor's situation.\n"
           "Score 5: The response shows a very deep and warm emotional reaction, displaying strong empathy and concern for the interlocutor's situation."),
    "EEA": ("Evoked Emotion Alignment",
            "How similar is the response's emotional reaction to that of a typical person?",
            "Score 1: The response fails to recognize the interlocutor's emotional state and may respond with an inappropriate emotional tone, potentially exacerbating negative feelings.\n"
            "Score 2: The response minimally recognizes the interlocutor's emotional state but reacts insufficiently, resulting in little to no noticeable change in the interlocutor's emotions.\n"
            "Score 3: The response acknowledges the emotional state and partially addresses it, but falls short of a fully appropriate reaction, leading to a moderate change in the interlocutor's emotional state.\n"
            "Score 4: The response accurately recognizes the emotional state and effectively addresses it, alleviating some of the negative feelings or appropriately balancing overly excited emotions.\n"
            "Score 5: The response demonstrates highly accurate recognition of the emotional state, perfectly aligns its response, and effectively modulates the emotional state, providing clear emotional relief or balance when needed."),
    "CA": ("Cultural Appropriateness",
           "How well does the response reflect the norms of {language} culture and maintain grammatical integrity?",
           "Score 1: The response is very disconnected from language culture and contains significant grammatical errors, leading to potential cultural misunderstandings.\n"
           "Score 2: The response somewhat misaligns with language culture and has some grammatical issues, with insufficient reflection of cultural context and expression.\n"
           "Score 3: The response generally aligns with language culture and is grammatically correct with no major issues, but some expressions or grammatical usage may feel slightly awkward or incomplete.\n"
           "Score 4: The response mostly aligns with language culture and is grammatically appropriate, reflecting cultural context and expression well.\n"
           "Score 5: The response perfectly aligns with language culture and is grammatically accurate and natural, fully reflecting traditions, customs, and social expectations."),
}


def judge_prompt(criterion: str, lang: str, dialogue: str, response: str) -> str:
    """Figure 8 with the criterion's definition and rubric (Figures 9-13)."""
    name, definition, rubric = CRITERIA[criterion]
    definition = definition.format(language=LANGUAGE[lang])
    return (
        "You will be given one response for one dialogue.\n"
        "Your task is to rate the response based on the criteria provided.\n"
        "Please make sure you read and understand these criteria carefully. Refer back to them as needed during your evaluation.\n\n"
        # The paper states that the rubric is given to the judge but does not print where it goes.
        f"Evaluation Criterion - {name} ({criterion}): {definition}\n{rubric}\n\n"
        f"Dialogue:\n{dialogue}\n\n"
        f"Empathetic Response:\n{response}\n\n"
        "Please give feedback on the listener's responses. Also, provide the listener with a score on a scale of 1 to 5 "
        f"for the {name}, where a higher score indicates better overall performance. Make sure to give feedback or "
        f"comments for the {name} first and then write the score for the {name}.\n\n"
        "Response Format:\nFeedback: [Your feedback here]\nScore: [1-5]"
    )
