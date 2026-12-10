# MindGate lessons

The courses, lessons and practice problems for the MindGate study app (`aseweli/mindgate`). The app downloads this
repository every 2 hours while it's open (or right away with Settings → Lessons → **Check now**) and keeps a copy for
offline study. A download with any error is not installed, so run the check below before you push.

The full format is in [AUTHORING.md](AUTHORING.md). This page is the short route to adding a class.

## Add a class

You need both repositories cloned side by side:

```bash
git clone https://github.com/aseweli/mindgate-lessons.git
```

```bash
git clone https://github.com/aseweli/mindgate.git
```

Run everything below from the `mindgate-lessons` folder.

### 1. Make the course

```bash
python3 tools/new.py course ece2372 --code "ECE 2372" --title "Digital Logic Design" --term "Spring 2027" --icon circuit
```

This writes `courses/ece2372/course.json` and adds the course to `mindgate.json`, which is the list of courses the app
shows, in order. Icons: `math`, `chem`, `physics`, `code`, `circuit` (a chip, for ECE) or `book`. Leave out any option
and the tool asks for it.

### 2. Add the units, in teaching order

```bash
python3 tools/new.py unit ece2372 u1 --title "Number systems and codes" --from 2027-01-20 --to 2027-02-03
```

### 3. Add lessons

```bash
python3 tools/new.py lesson ece2372 ece-1.1-number-systems --title "Number systems" --section 1.1
```

A lesson goes at the end of the last unit unless you pass `--unit u2`. It starts as a working skeleton:

| File | What to write |
| --- | --- |
| `lesson.json` | the objective, key terms, common mistakes, how the exam tests it, a worked example, flashcards and an "I can…" checklist |
| `learn.md` | the explanation, in Markdown with `$math$` |
| `problems/practice-01.json` and `.md` | a sample problem with random numbers. Copy it for each new problem (`practice-02`, …) and list them in the Practice tab |

Every place to fill in says `TODO`. The check lists any you leave behind.

### 4. Add the exams

```bash
python3 tools/new.py exam ece2372 exam1 --title "Exam 1" --at 2027-02-24 --after-unit u2 --covers u1,u2
```

`--covers` lists the units its practice exam draws problems from. Only use dates from the syllabus.

### 5. Fill in the course details

Open `courses/ece2372/course.json` and replace the `TODO`s in `rules` (calculator allowed? exact answers?) and `notes`
(grading and policies, shown on the course page). Add `textbook` and `resources` if the class has them
([AUTHORING.md §3](AUTHORING.md#3-coursejson)).

### 6. Check and preview

```bash
python3 ../mindgate/tools/check_content.py . --course ece2372
```

It must end with `RESULT: ALL OK`. To see the class in the app before pushing:

```bash
../mindgate/run.sh --lessons "$PWD"
```

Leave it running while you write. The page reloads the lessons a second or two after you save a file, and shows the first
error if an edit broke something.

### 7. Push

```bash
git add courses mindgate.json && git commit -m "Add ECE 2372" && git push
```

The app picks it up within 2 hours, or right away with Settings → Lessons → **Check now**.

## Let Codex or Claude build it

To have a model write a whole course from your syllabus, slides and homework, use
[prompts/spring2027-codex.md](prompts/spring2027-codex.md): the shared prompt, then that course's block. For a new
semester, copy a course block and change the course details and the folder name. The model should start with
`tools/new.py` and run the check after every unit.

## Which answer type to use

| The skill | Answer type |
| --- | --- |
| an expression (a derivative, a simplified form) | `formula`, or `formula_c` for antiderivatives |
| an exact or decimal value | `number` (`"exact": true` for no-calculator classes) |
| a number with units or significant figures | `quantity` |
| a vector, with or without units | `vector` |
| a logic expression | `boolean` |
| binary, octal or hex, two's complement | `radix` |
| a concept or an exam-style multiple choice | `choice` with `explanations` |
| several values, a range, an order | `list`, `interval`, `order` |
| a Lewis structure | `lewis` |

The fields for each are in [AUTHORING.md §6](AUTHORING.md#6-answer-types), and graphs, K-maps, bit explorers, timing
diagrams, vectors and memory diagrams for lessons are in [§2.1](AUTHORING.md#21-interactive-visuals).

## Other tasks

- **Hide a lesson while you work on it:** start its folder name with `_` (and leave it out of the unit's `lessons`).
- **End of semester:** take the course id out of `mindgate.json`. Its folder and your progress stay, so you can bring it
  back.
- **Change the order of courses:** reorder `mindgate.json`.
- **Move a lesson to another unit:** move its id between the units' `lessons` lists in `course.json`.
