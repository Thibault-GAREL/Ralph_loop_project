"""Kaggle entry point: the cross-family judge (Qwen3.5-9B) on the exported prompts.

Runs on Kaggle's two free T4 GPUs (fp16, about 19 GB split over both cards). The prompts
come from `python -m src.judge export` (src/kaggle/shipped/*.json, shipped with the code), the
verdicts go to outputs/results/judge-<model>_run-NN_date-.../verdicts.jsonl, which
`kaggle_tools.py fetch` brings home and `python -m src.judge import` dispatches.

    python src/kaggle/kaggle_tools.py push --entry src.kaggle.judge_kaggle --hours 1
    python src/kaggle/kaggle_tools.py push --cpu --entry src.kaggle.judge_kaggle -- --model Qwen/Qwen3.5-0.8B --limit 3

Settings follow what worked on Kaggle for J-space: fp16 (bf16 is 3.6 times slower on a T4),
greedy decoding, thinking disabled in the chat template.
"""

from __future__ import annotations

import argparse
import json
import os
import time

from src.config import config
from src.judge import KAGGLE_INPUT, parse_verdict
from src.kaggle.kaggle_session import KaggleSession
from src.run_logger import RunLogger


def load_prompts(limit: int | None) -> list[dict]:
    manifest = json.loads((KAGGLE_INPUT / "manifest.json").read_text(encoding="utf-8"))
    items = []
    for name in manifest["files"]:
        items.extend(json.loads((KAGGLE_INPUT / name).read_text(encoding="utf-8")))
    return items[:limit] if limit else items


def load_model(model_id: str, use_gpu: bool):
    import torch  # imported after HF_HOME is set, so the weights are cached outside the outputs
    from transformers import AutoModelForCausalLM, AutoModelForImageTextToText, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    kwargs = {"dtype": torch.float16, "device_map": "auto"} if use_gpu else {"dtype": torch.float32}
    last_error = None
    for auto in (AutoModelForCausalLM, AutoModelForImageTextToText):
        try:
            model = auto.from_pretrained(model_id, **kwargs)
            return tokenizer, model.eval()
        except (ValueError, KeyError) as error:   # Qwen3.5 checkpoints are image-text-to-text
            last_error = error
    raise RuntimeError(f"cannot load {model_id}: {last_error}")


def generate(tokenizer, model, prompt: str, max_new_tokens: int) -> tuple[str, int, int]:
    import torch

    messages = [{"role": "user", "content": prompt}]
    try:
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True,
                                             enable_thinking=False)
    except TypeError:
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(text, return_tensors="pt").to(model.device)
    with torch.inference_mode():
        out = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    new_tokens = out[0, inputs["input_ids"].shape[1]:]
    return tokenizer.decode(new_tokens, skip_special_tokens=True), inputs["input_ids"].shape[1], len(new_tokens)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default=config.JUDGE_MODEL)
    parser.add_argument("--limit", type=int, help="only the first N prompts (smoke test)")
    parser.add_argument("--max-new-tokens", type=int, default=256)
    args = parser.parse_args()

    ks = KaggleSession()
    os.environ.setdefault("HF_HOME", str(ks.data_dir("hf")))
    import torch

    use_gpu = torch.cuda.is_available()
    prompts = load_prompts(args.limit)
    name = "judge-" + args.model.split("/")[-1].lower()
    with RunLogger(name, experiment=config.EXPERIMENT) as run, ks.guard(run):
        run.config({"judge_model": args.model, "prompts": len(prompts), "gpu": use_gpu,
                    "gpus": torch.cuda.device_count(), "dtype": "float16" if use_gpu else "float32",
                    "max_new_tokens": args.max_new_tokens, "decoding": "greedy, thinking off"})
        start = time.time()
        tokenizer, model = load_model(args.model, use_gpu)
        run.log(f"modele charge en {time.time() - start:.0f} s sur {torch.cuda.device_count()} GPU")
        out_path = run.results_dir / "verdicts.jsonl"
        done = 0
        with out_path.open("a", encoding="utf-8") as fh:
            for k, item in enumerate(run.track(prompts, desc="judge")):
                t0 = time.time()
                answer, n_in, n_out = generate(tokenizer, model, item["prompt"], args.max_new_tokens)
                verdict, reason = parse_verdict(answer)
                row = {"run_id": item["run_id"], "iter": item["iter"], "judge": "judge",
                       "done": verdict == "DONE", "model": args.model, "verdict": verdict, "reason": reason,
                       "prompt_tokens": n_in, "output_tokens": n_out, "cost_usd": 0.0,
                       "seconds": round(time.time() - t0, 1)}
                fh.write(json.dumps(row) + "\n")
                fh.flush()
                done += row["done"]
                run.metric(step=k, **{"judge/seconds": row["seconds"], "judge/prompt_tokens": n_in,
                                      "judge/done": float(row["done"]),
                                      "judge/unparsed": float(verdict == "UNPARSED")})
                ks.tick()
                if ks.time_up():
                    ks.stop(run, f"budget de temps atteint apres {k + 1} prompts")
                    break
        run.log(f"verdicts : {out_path} ({done} DONE)")
        run.done()


if __name__ == "__main__":
    main()
