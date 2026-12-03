"""LoRA fine-tune a small student model on data.jsonl. Run on a GPU (e.g. Colab T4)."""
import argparse

from datasets import load_dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--student", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    p.add_argument("--data", default="data.jsonl")
    p.add_argument("--out", default="student-lora")
    p.add_argument("--epochs", type=int, default=3)
    a = p.parse_args()

    ds = load_dataset("json", data_files=a.data, split="train").train_test_split(test_size=0.05, seed=0)
    trainer = SFTTrainer(
        model=a.student,
        train_dataset=ds["train"],
        eval_dataset=ds["test"],
        peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules="all-linear", task_type="CAUSAL_LM"),
        args=SFTConfig(
            output_dir=a.out,
            num_train_epochs=a.epochs,
            per_device_train_batch_size=2,
            gradient_accumulation_steps=8,
            learning_rate=2e-4,
            logging_steps=5,
            eval_strategy="epoch",
            fp16=True,
            gradient_checkpointing=True,
        ),
    )
    trainer.train()
    trainer.save_model(a.out)


if __name__ == "__main__":
    main()
