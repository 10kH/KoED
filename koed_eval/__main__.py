import argparse
import json
import re
import statistics
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from tqdm import tqdm

from .data import DEFAULT_DATA, Item, load, parse_emotions, select, to_item
from .llm import ChatModel
from .prompts import CRITERIA, emotion_list, judge_prompt, stage1_prompt, stage2_prompt

_SCORE = re.compile(r"score\W*:?\W*([1-5])\b", re.IGNORECASE)
_SPEAKER_PREFIX = re.compile(r"^\s*(\*\*)?(listener|리스너|청자)(\*\*)?\s*[:：]\s*", re.IGNORECASE)


def _done_ids(out: Path) -> set[str]:
    if not out.exists():
        return set()
    with open(out, encoding="utf-8") as f:
        return {json.loads(line)["conv_id"] for line in f if line.strip()}


def _run(items: list, worker, out: Path, workers: int) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    done = _done_ids(out)
    todo = [it for it in items if it["conv_id"] not in done]
    print(f"{len(done)} already in {out}, {len(todo)} to run")
    lock = threading.Lock()
    with open(out, "a", encoding="utf-8") as f, ThreadPoolExecutor(workers) as pool:
        futures = [pool.submit(worker, it) for it in todo]
        for fut in tqdm(as_completed(futures), total=len(futures)):
            record = fut.result()
            with lock:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                f.flush()


def _items(args) -> list[Item]:
    dialogues = select(load(args.data), args.emotions, args.sample, args.seed)
    return [to_item(d, args.lang) for d in dialogues]


def _emotion_menu(args) -> str:
    return emotion_list(args.lang, args.emotions == 34, args.jeong_han)


def _model(args) -> ChatModel:
    return ChatModel(args.model, args.base_url, args.api_key_env, reasoning_budget=args.reasoning_budget)


def cmd_recognize(args) -> None:
    model, menu = _model(args), _emotion_menu(args)

    def worker(item: Item) -> dict:
        prompt = stage1_prompt(args.lang, item.context, menu, args.emotions, single=True)
        raw = model.chat([{"role": "user", "content": prompt}], args.temperature, args.stage1_max_tokens)
        labels = parse_emotions(raw)
        pred = labels[0] if labels else None
        return {"conv_id": item.conv_id, "gold": item.gold, "pred": pred,
                "correct": pred in item.gold, "raw": raw}

    _run([vars(i) for i in _items(args)], lambda d: worker(Item(**d)), args.out, args.workers)
    cmd_report(argparse.Namespace(files=[args.out]))


def _clean_response(text: str) -> str:
    text = _SPEAKER_PREFIX.sub("", text.strip())
    return text.strip().strip('"“”')


def cmd_generate(args) -> None:
    model, menu = _model(args), _emotion_menu(args)

    def worker(item: Item) -> dict:
        stage1 = [{"role": "user", "content": stage1_prompt(args.lang, item.context, menu, args.emotions, single=False)}]
        stage1_raw = model.chat(stage1, args.temperature, args.stage1_max_tokens)
        identified = parse_emotions(stage1_raw)
        stage2 = stage1 + [
            {"role": "assistant", "content": stage1_raw},
            {"role": "user", "content": stage2_prompt(args.lang, ", ".join(identified) or stage1_raw)},
        ]
        response = _clean_response(model.chat(stage2, args.temperature, args.max_tokens))
        return {"conv_id": item.conv_id, "lang": args.lang, "gold": item.gold, "identified": identified,
                "context": item.context, "reference": item.reference, "response": response,
                "stage1_raw": stage1_raw, "model": args.model}

    _run([vars(i) for i in _items(args)], lambda d: worker(Item(**d)), args.out, args.workers)


def cmd_judge(args) -> None:
    model = _model(args)
    with open(args.generations, encoding="utf-8") as f:
        generations = [json.loads(line) for line in f if line.strip()]

    def worker(gen: dict) -> dict:
        scores, feedback = {}, {}
        for criterion in args.criteria:
            prompt = judge_prompt(criterion, gen["lang"], gen["context"], gen["response"])
            raw = model.chat([{"role": "user", "content": prompt}], args.temperature, args.max_tokens)
            found = _SCORE.findall(raw)
            scores[criterion] = int(found[-1]) if found else None
            feedback[criterion] = raw
        return {"conv_id": gen["conv_id"], "lang": gen["lang"], "gold": gen["gold"], "scores": scores,
                "feedback": feedback, "judge": args.model, "generator": gen.get("model")}

    _run(generations, worker, args.out, args.workers)
    cmd_report(argparse.Namespace(files=[args.out]))


def cmd_report(args) -> None:
    for path in args.files:
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
        print(f"== {path} ({len(rows)} dialogues)")
        if rows and "correct" in rows[0]:
            unparsed = sum(r["pred"] is None for r in rows)
            acc = sum(r["correct"] for r in rows) / len(rows)
            print(f"emotion recognition accuracy: {acc:.2%}  (unparsed answers: {unparsed})")
        elif rows and "scores" in rows[0]:
            for criterion in CRITERIA:
                values = [r["scores"][criterion] for r in rows if r["scores"].get(criterion) is not None]
                missing = sum(r["scores"].get(criterion) is None for r in rows)
                if values:
                    print(f"{criterion:>4}: {statistics.mean(values):.2f}  (n={len(values)}, unparsed={missing})")
        else:
            print("not a recognize or judge output file")


def _common(p: argparse.ArgumentParser, temperature: float, max_tokens: int) -> None:
    p.add_argument("--model", required=True, help="model name at the endpoint")
    p.add_argument("--base-url", default=None, help="OpenAI-compatible endpoint; default: OPENAI_BASE_URL or OpenAI")
    p.add_argument("--api-key-env", default="OPENAI_API_KEY", help="environment variable holding the API key")
    p.add_argument("--out", type=Path, required=True, help="JSONL output; existing rows are kept and skipped")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--temperature", type=float, default=temperature)
    p.add_argument("--max-tokens", type=int, default=max_tokens)
    p.add_argument("--reasoning-budget", type=int, default=4096,
                   help="extra tokens allowed for hidden reasoning once a reasoning model is detected")


def _dataset(p: argparse.ArgumentParser) -> None:
    p.add_argument("--data", type=Path, default=DEFAULT_DATA)
    p.add_argument("--lang", choices=["ko", "en"], default="ko", help="ko: KoED, en: the parallel ED conversations")
    p.add_argument("--emotions", type=int, choices=[32, 34], default=34,
                   help="32: shared ED emotions only; 34: also jeong and han dialogues and labels")
    p.add_argument("--jeong-han", choices=["un", "simple", "kr", "en"], default="simple",
                   help="how jeong and han are described in the emotion list (paper Section 5.1)")
    p.add_argument("--sample", type=int, default=None, help="evaluate a random subset of this size")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--stage1-max-tokens", type=int, default=1024)


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m koed_eval")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("recognize", help="Stage 1 emotion recognition accuracy (paper Section 4.2, Table 1)")
    _dataset(p); _common(p, temperature=1.0, max_tokens=256)
    p.set_defaults(func=cmd_recognize)

    p = sub.add_parser("generate", help="two-stage empathetic response generation (paper Section 4.3)")
    _dataset(p); _common(p, temperature=1.0, max_tokens=256)
    p.set_defaults(func=cmd_generate)

    p = sub.add_parser("judge", help="LLM-as-judge scores on EX/IP/ER/EEA/CA (paper Figures 8-13)")
    p.add_argument("--generations", type=Path, required=True, help="output of `generate`")
    p.add_argument("--criteria", nargs="+", choices=list(CRITERIA), default=list(CRITERIA))
    _common(p, temperature=0.0, max_tokens=1024)
    p.set_defaults(func=cmd_judge)

    p = sub.add_parser("report", help="summarize recognize or judge outputs")
    p.add_argument("files", nargs="+", type=Path)
    p.set_defaults(func=cmd_report)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
