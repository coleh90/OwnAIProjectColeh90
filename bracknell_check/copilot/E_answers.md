# Job E: Fo's answers, sorted into what can be built

**Your folder:** `bracknell_check/copilot/e_answers/`

Fo, another assistant, has looked at several hundred places in Bracknell on Street View and written down what stands there: walls, railings, signs, road lines, fronts of houses. These words are to correct the town in the game. Not every answer fits its question, and some contradict each other. Read each one once, with care, and write down what it is good for, so that nobody has to read them all again.

## Read first (paths from `bracknell_check/`)
- `fo/README.md`: the rules Fo had.
- `fo_review/REVIEW.md`: how a Claude checked the first 64 answers. Be as strict as that. Some of those answers have changed since: judge what stands in the files today.
- `fo/LOOKS_01.csv` to `LOOKS_06.csv`, the questions, and `fo/ANSWERS_01.csv` to `ANSWERS_06.csv`, the answers. They belong together by `order`. On 2 January 2027 there were 378 answers.

## What to make
**1. `sorted.csv`**, one row for each answer, in the order of the numbers:

| column | what |
|---|---|
| `order` | the number, four digits |
| `topic` | one of `road lines`, `kerb and surface`, `sign`, `traffic light`, `lamp`, `railing or barrier`, `wall or fence`, `plants`, `house`, `shop or public building`, `car park`, `subway`, `bridge`, `street things`, `other` |
| `verdict` | `yes`: it answers the question, and somebody can build it. `part`: some of it. `no`: nothing usable |
| `build` | what can be built, for each thing `thing, side, material or colour, size or number`, things parted by `; `. Empty for `no` |
| `quote` | the words of the answer that this rests on, exactly as they stand there, 25 words at most. Empty for `no` |
| `month` | like `2025-05`, the newest one named; empty if there is none |
| `old` | `yes` if that month is before 2021, otherwise empty |
| `side` | `no` if it says left or right, its two addresses look different ways, and it doesn't say which one is meant; otherwise empty |
| `clash` | the numbers of answers that say something else about the same thing, parted by a blank |
| `why` | for `part` and `no`: what is missing, 12 words at most |

<example>
0460,wall or fence,part,"guard rail, left, grey steel beam, along the top of a grass bank; wall, right, tan to orange-brown, about person height; railing, right, grey upright bars, on that wall","right a tan or orange-brown brick-or-rendered wall about person height with a grey vertical-bar railing on top",2025-05,,,,brick or render isn't settled
</example>

**2. `near.py` and `clashes.md`.** Each address in the questions holds a place and a direction (`viewpoint=latitude,longitude`, `heading=`). `near.py` lists the pairs of answers whose places lie less than 40 m apart. Read each pair. Where two contradict each other, `clashes.md` has both quotes, and which one is likelier and why: the newer picture, the nearer place, the one that says more.

**3. `again.csv`**, at most 60 questions worth asking again: `order`, `missing`, `ask` (one clear question, 25 words at most). First come those in streets where no other answer helps.

**4. `test_sorted.py`**, standard library only: every answer has exactly one row, and no row is without an answer; only the words allowed above; each quote stands word for word in its answer; `yes` and `part` have something in `build` and `quote`, `no` hasn't; months are months; a clash is named on both sides.

## How to work
- **Read every answer yourself**, 20 to 30 at a time, and commit after each list. Don't sort by looking for words: "No railings in either view" isn't a railing. But it is worth something: `build` then says `no railing, both sides`.
- An answer that says a lot, but not what was asked, is `part` at best. When in doubt take the lower one.
- Names of firms stay out: `shop board, plain red`.
- If time runs short, finish whole lists in this order: 2, 3, 4, 1, 5, 6.

## Finished when
`python test_sorted.py` says `all right`, and `RESULTS.md` has its output, a table of the verdicts by list and by topic, and the twenty answers that would change the town most, one line each.
