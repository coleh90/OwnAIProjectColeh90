"""Builds a diverse set of coding prompts by combining tasks, languages and styles."""
import itertools
import json
import random

TASKS = [
    "reverse a linked list", "parse a CSV file", "implement an LRU cache",
    "debounce a function", "binary search", "merge two sorted arrays",
    "validate an email address", "read a JSON config with defaults",
    "retry an HTTP request with backoff", "find duplicate files by hash",
    "implement a rate limiter", "flatten a nested list", "detect a cycle in a graph",
    "write a CLI that counts words", "implement a stack using two queues",
]
LANGUAGES = ["Python", "JavaScript", "Go", "Rust", "TypeScript"]
STYLES = [
    "Write the code with a short explanation.",
    "Write the code and include unit tests.",
    "Find and explain the bug in a naive version, then give a fixed one.",
    "Explain the time and space complexity, then give the code.",
]


def build(n: int, seed: int = 0) -> list[str]:
    combos = list(itertools.product(TASKS, LANGUAGES, STYLES))
    random.Random(seed).shuffle(combos)
    return [f"In {lang}, {task}. {style}" for task, lang, style in combos[:n]]


if __name__ == "__main__":
    print(json.dumps(build(5), indent=2))
