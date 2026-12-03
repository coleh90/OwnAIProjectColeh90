# distill-coder

Distill a local teacher model into a small coding assistant.

1. **Teacher:** install [Ollama](https://ollama.com) and run `ollama pull qwen2.5-coder:7b`.
2. **Generate data** (any machine, no GPU needed):
   `python generate.py --n 300`. This writes `data.jsonl`.
   Use `--teacher` to pick another model. Check its license first.
3. **Train** (GPU or Colab): `pip install -r requirements.txt && python train.py`.
   This writes the LoRA adapter to `student-lora/`.
4. **Use:** load the adapter with `peft.PeftModel.from_pretrained(base, "student-lora")`.

Start with a few hundred examples to verify the pipeline, then scale to several thousand.
Hold out prompts and compare the student with the base model before trusting it.
