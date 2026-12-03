"""Query the teacher (Ollama) and save prompt/answer pairs as JSONL for fine-tuning."""
import argparse
import json
import urllib.request

from prompts import build

SYSTEM = "You are an expert programmer. Give correct, concise, idiomatic answers."


def ask(host: str, model: str, prompt: str) -> str:
    body = json.dumps({
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt},
        ],
    }).encode()
    req = urllib.request.Request(f"{host}/api/chat", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["message"]["content"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--teacher", default="qwen2.5-coder:7b")
    p.add_argument("--host", default="http://localhost:11434")
    p.add_argument("--n", type=int, default=300)
    p.add_argument("--out", default="data.jsonl")
    a = p.parse_args()

    with open(a.out, "a") as f:
        for i, prompt in enumerate(build(a.n), 1):
            try:
                answer = ask(a.host, a.teacher, prompt)
            except Exception as e:
                print(f"[{i}] skipped: {e}")
                continue
            f.write(json.dumps({"messages": [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": answer},
            ]}) + "\n")
            f.flush()
            print(f"[{i}/{a.n}] ok")


if __name__ == "__main__":
    main()
