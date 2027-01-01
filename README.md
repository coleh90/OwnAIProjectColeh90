# OwnAIProjectColeh90

Two projects share this repository.

| project | where | what it is |
|---|---|---|
| **distill-coder** | branch `main`: `generate.py`, `prompts.py`, `train.py` | teaches a small coding assistant by letting it learn from a bigger model on your own computer |
| **Project Bracknell** | branch [`bracknell-check`](https://github.com/coleh90/OwnAIProjectColeh90/tree/bracknell-check), folder `bracknell_check/` | scripts, data, 3D shapes and tests for a model of Bracknell, Berkshire, that you can walk round at true scale in Unreal Engine 5 |

The Bracknell branch is large, about 700 MB. This gets only the AI project:

```
git clone --single-branch --branch main https://github.com/coleh90/OwnAIProjectColeh90.git
```

## distill-coder

### How it works
1. A **teacher** (Qwen2.5-Coder 7B unless you choose another) answers a list of coding questions. It runs on your own computer with [Ollama](https://ollama.com).
2. The questions and answers are saved as training examples in `data.jsonl`.
3. A smaller **student** (Qwen2.5-Coder 1.5B) learns from them with LoRA, which trains a small add-on instead of the whole model.

| file | what it does |
|---|---|
| `prompts.py` | makes the questions: 15 tasks in 5 languages, asked in 4 ways |
| `generate.py` | puts them to the teacher and writes `data.jsonl` |
| `train.py` | trains the student and writes the add-on to `student-lora/` |

### Run it
You need Python 3.10 or newer and Ollama. Making the data works without a graphics card. Training needs an NVIDIA one, or a free Google Colab session with a T4.

```
ollama pull qwen2.5-coder:7b
python generate.py --n 300

pip install -r requirements.txt
python train.py
```

| option | for | unless you set it |
|---|---|---|
| `--teacher` | another Ollama model as the teacher | `qwen2.5-coder:7b` |
| `--host` | Ollama on another computer | `http://localhost:11434` |
| `--n` | how many questions | 300 |
| `--student` | another model to train | `Qwen/Qwen2.5-Coder-1.5B-Instruct` |
| `--epochs` | how often training goes through the data | 3 |

### Use the result
An example, not run yet:

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
tok = AutoTokenizer.from_pretrained(base)
model = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(base), "student-lora")

question = [{"role": "user", "content": "In Python, reverse a linked list."}]
inputs = tok.apply_chat_template(question, add_generation_prompt=True, return_dict=True, return_tensors="pt")
answer = model.generate(**inputs, max_new_tokens=400)
print(tok.decode(answer[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True))
```

### Where it stands
The whole chain has been run with a stand-in teacher and a tiny model (4 December 2026). No run with the real models is recorded here yet. Known limits:

- **300 questions at most.** A higher `--n` gives no more. To get more, add to the lists in `prompts.py`.
- **A second run adds to `data.jsonl`** and asks the same questions again. Delete the file first to start over.
- **Long answers are cut off at 1,024 tokens** in training, which is TRL's default. Set `max_length` in `SFTConfig` to change it.
- **The student learns to write the questions as well,** not only the answers.
- **Nothing measures yet whether the student got better.** Keep some questions back and compare it with the untrained one before you trust it.
- **Versions in `requirements.txt` aren't fixed,** so a newer library may need changes.
- **Check the licence and terms of any teacher you choose.** Some services don't allow their answers to be used to train other models.

## Project Bracknell
A model of the town that you can walk round, drive through, and ride through on buses and trains that run to a real weekday timetable. The Unreal project itself isn't here. This branch holds the parts that can be built and tested without it.

### Where to look
Everything is in [`bracknell_check/`](https://github.com/coleh90/OwnAIProjectColeh90/tree/bracknell-check/bracknell_check).

| file or folder | what is in it |
|---|---|
| `HANDOVER.md` | start here: what is new, and which copy of a script counts |
| `TASKS.md` | the jobs, done and still to do |
| `round2/SUMMARY.md`, `round4/SUNDAY.md` | what is ready for the game, and the order it goes in |
| `bench/` | one folder for each subject, with its scripts, data, tests and a `RESULTS.md`: cars, traffic and its lights, buses, trains, sat-nav and voices, car parks, people, sound, grass |
| `all_scripts/`, `SCRIPTS.md` | the scripts that build and run the game, and what each one does |
| `west/` | how old the streets are and what kinds of homes stand there, worked out from public sales records |
| `fo/`, `fo_review/` | descriptions of how real places look, and a check of them |
| `round4/install/` | puts finished scripts into the game one step at a time, and takes them out again |

### Run the tests
With Python 3.11, on a computer where you can install things:

```
git clone --single-branch --branch bracknell-check https://github.com/coleh90/OwnAIProjectColeh90.git
cd OwnAIProjectColeh90
python3.11 -m venv env
env/bin/pip install -r bracknell_check/requirements.txt
PATH=$PWD/env/bin:$PATH python3 bracknell_check/run_all.py
```

It runs every test and shows one table at the end, in under ten minutes.

### How a piece gets into the game
1. It is measured or looked up, mostly in open data: maps, laser surveys, timetables, traffic counts.
2. A script builds it, and a test checks it here, without Unreal.
3. Somebody else checks the result again.
4. Only then does it go into the Unreal project, by hand. Nothing goes from here straight into the game.

The rule for all of it: only what you would really see in Bracknell.

### Credits
- **Roads, paths, outlines and names:** © OpenStreetMap contributors, Open Database Licence (ODbL) 1.0. Files made from that data fall under the same licence.
- **Heights:** Environment Agency LIDAR, Open Government Licence v3.0. © Environment Agency copyright and/or database right 2020. All rights reserved.
- **Bus timetables and stops, traffic counts, fuel station hours:** Department for Transport (Bus Open Data Service, NaPTAN, road traffic statistics) and Fuel Finder, Open Government Licence v3.0.
- **Ages and kinds of homes:** Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0.
- **People:** MakeHuman (CC0) and Microsoft's Rocketbox library (MIT).
- **Voices:** made with Kokoro (Apache 2.0). None is a copy of a real person's voice.
- **Traffic:** simulated with Eclipse SUMO.

## How it was made
Most of the code was written by AI assistants (Claude, GitHub Copilot and Fo) from the owner's ideas and descriptions. They also test and check each other's work.

## Licence
None has been chosen yet, so please ask before you reuse the code or the shapes. Data and parts made by others keep their own licences, listed in the credits.

This is a hobby project. It isn't connected with Bracknell Forest Council, or with any company, school or shop that appears in the model.
