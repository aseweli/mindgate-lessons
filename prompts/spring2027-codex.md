# Prompts for Codex: build the Spring 2027 courses for MindGate

The four courses: ECE 2372, ECE 2305, MATH 1452 and PHYS 1408. Build one course per Codex task. That keeps each
task small enough to check properly, and a mistake in one course never blocks the others.

**Before you start:** put each course's files (syllabus, schedule, slides, homework, old exams, lab handouts) in its
own folder:

- `Downloads/ECE 2372`
- `Downloads/ECE 2305`
- `Downloads/MATH 1452`
- `Downloads/PHYS 1408`

**For each course:**

1. Paste the **shared prompt** below into Codex.
2. Paste that course's **course block** after it.
3. Codex should reply with a plan first. Read it and answer its questions, then tell it to go ahead.

Codex works straight from GitHub. It needs no local copy of MindGate or of the lessons.

---

## Shared prompt

You are building a complete course for **MindGate**, my study app, from my class files. Work like this:

1. Clone `https://github.com/aseweli/mindgate-lessons` (the lessons) and `https://github.com/aseweli/mindgate` (the
   app; you only need it to run the checker). Read `mindgate-lessons/AUTHORING.md` completely before writing
   anything. It is the exact format the app reads. Only the block types, answer types and fields it lists exist, and
   anything else makes the app reject the whole course. Look at `courses/math1451` and `courses/engr1330` for finished
   examples.
2. Read every file in my course folder (named in the course block below). These files are the source of truth for
   topics, order, dates, exams and grading.
3. **First reply: a plan only.** List:
   - the units with their dates;
   - every exam or quiz block, with dates and what each covers;
   - the lessons in each unit (id, title, and one line on what each covers);
   - anything missing or unclear in my files.

   Then stop and wait for my OK.
4. Once I say OK, work on a new branch:
   - start the course with `python3 tools/new.py course <id> ...`, then add each unit, lesson and exam with
     `tools/new.py unit`, `lesson` and `exam` (see `README.md`). It writes valid skeletons and adds the course to
     `mindgate.json`;
   - fill in every `TODO` it leaves, one unit at a time;
   - after every unit, run `python3 ../mindgate/tools/check_content.py .` from the `mindgate-lessons` folder and fix
     everything it reports, including the warnings about `TODO:` placeholders (`// TODO` comments in starter code are
     fine).
5. When the checker passes, push the branch, open a pull request into `main` and merge it. Then tell me:
   - every lesson;
   - every exam with its date;
   - anything I should check or fill in.

What each lesson contains (AUTHORING.md §9, the quality bar):

- **Learn**: why it matters; `terms`; the idea built up from simple to exam level; `formulas` where there are any;
  `callout` blocks (`warn` for the 2–4 classic mistakes, `exam` for how this course tests it); and 1–2 inline
  `problem` blocks right after the ideas they practice.
- **Examples**: 2–4 `worked_example` blocks, each step with a `why`.
- **Practice**: 6–10 graded problems, easy to exam level (`difficulty` 1 to 5). Each has 3 hints, a full `solution`
  and `tests`. Use random `vars` (§5.1) wherever the numbers can change, so I get a fresh version each time.
- **Exam review**: `flashcards`, a `checklist` of "I can…" statements, and 3–5 mixed exam-style problems.

Rules:

- **Never invent a date, an exam or a policy.** If something is missing from my files, leave it out and tell me.
- Everything must be original. Use my homework and slides as the list of topics and the level to aim for, but don't
  copy their wording or their problems.
- Every answer must be correct. Work each problem out yourself, and compute every `value` from its `vars`.
- Pick the answer type that grades the real skill (§6):
  - `formula` for expressions;
  - `number` for exact values;
  - `quantity` for numbers with units and significant figures;
  - `vector` for vector answers;
  - `boolean` for logic expressions;
  - `radix` for binary, octal and hex;
  - `choice` with `explanations` for concept questions;
  - `list`, `interval` and `order` where they fit.
- JSON must be valid. Put long text in `.md` files and code in `.py`, `.c` or `.v` files next to `lesson.json`.
- Videos: add a `video` block only if you are sure the YouTube id is real and on topic.

---

## Course blocks

### ECE 2372

> Course folder: `Downloads/ECE 2372`. Course id `ece2372`, `"icon": "circuit"`. Use the official title, section and
> term from the syllabus.
>
> This is a digital logic and digital systems course. Lean on these MindGate features:
> - **`boolean` answers** for simplifying expressions, writing SOP/POS forms (`"form": "sop"` or `"pos"`, or
>   `"minimal"` for K-map answers), De Morgan, and "write the expression for this circuit".
> - **`radix` answers** for number systems: binary, octal and hex conversions; fixed widths with `bits`; two's
>   complement with `signed`.
> - **`list` answers** for minterm and maxterm lists (Σm(1,3,5)).
> - **Verilog `editor` blocks** (`"language": "verilog"`) for any HDL in the course: a module plus a testbench that
>   prints a truth table or dumps a waveform (§4.1). Starter code with `// TODO`, and the full solution in a
>   `worked_example`.
> - `figure` blocks for circuit diagrams. Draw them as SVG files in the lesson folder.
> - Interactive ` ```kmap `, ` ```truthtable `, ` ```bits `, ` ```wave `, ` ```circuit ` and ` ```fsm ` blocks
>   (AUTHORING.md §2.1) in explanations and worked examples: K-maps students can click, truth tables, two's complement,
>   flip-flop timing diagrams, gate circuits with switchable inputs, and state machines students step through.
>
> If the syllabus shows the course uses a different HDL or tool, tell me in the plan.

### ECE 2305

> Course folder: `Downloads/ECE 2305`. Course id `ece2305`, `"icon": "code"`. Use the official title, section and
> term from the syllabus.
>
> This is a C programming course. Lean on these MindGate features:
> - **C `editor` blocks** (`"language": "c"`) in every lesson's Code tab:
>   - starter `main.c` with `// TODO` comments, and `stdin` when the program reads input;
>   - the task in `md`, with the expected output for the sample input;
>   - the full solution in a `worked_example`, never in the starter file.
> - Graded problems such as:
>   - "What does this program print?" (`text`, `number` or `list`);
>   - "Which line has the bug?" (`choice` with `explanations`);
>   - "What is `x` after this loop?" (`number`, with `vars`).
> - **`radix` answers** for bitwise operators, masks, `0x` literals, `sizeof` and integer overflow (`bits`, `signed`).
> - Pointers and memory: ask for values and addresses step by step. Draw the memory with ` ```memory ` blocks
>   (AUTHORING.md §2.1), including structs, linked lists and `frame` rows for function calls (pass by value vs.
>   pointer), and use ` ```bits ` for bitwise operators and masks.
>
> Only use the C standard and libraries the course uses, and make every program compile with plain `cc` (no extra
> flags).

### MATH 1452

> Course folder: `Downloads/MATH 1452`. Course id `math1452`, `"icon": "math"`. Use the official title, section and
> term from the syllabus.
>
> This is Calculus II. Follow the MATH 1451 course in this repository for style and depth. Typical topics, in the
> order of my schedule: integration techniques (substitution review, parts, trig integrals and substitution, partial
> fractions), improper integrals, applications (area, volume, arc length, surface area, work), sequences and series
> with the convergence tests, power series and Taylor series, and parametric and polar curves.
>
> Lean on these MindGate features:
> - `formula_c` for antiderivatives (+ C required);
> - `number` with `"allow": ["DNE", "INF"]` for improper integrals and limits;
> - `choice` with `explanations` for "which test shows convergence";
> - `interval` for the interval of convergence;
> - `formula` for Taylor polynomials;
> - `vars` everywhere, so every integral has fresh numbers;
> - ` ```graph ` blocks (AUTHORING.md §2.1) in explanations: Riemann sums with an `n` slider, areas between curves,
>   `seq … | sums` for series, `taylor … at a` for Taylor polynomials, `slope dy/dx = …` for slope fields and Euler's
>   method, `parametric` / `r = …` curves and `shade r = …` for polar area.
> - ` ```solid ` blocks for every volume-of-revolution lesson (disks, washers and shells about any line).
>
> Add an `exam` callout in every lesson saying how my exams test it (calculator rules from the syllabus).

### PHYS 1408

> Course folder: `Downloads/PHYS 1408`. Course id `phys1408`, `"icon": "physics"`. Use the official title, section
> and term from the syllabus.
>
> This is calculus-based mechanics. Lean on these MindGate features:
> - **`quantity` answers** with SI `units` and `sigfigs` for every numeric answer, and `vars` for the givens, so each
>   attempt has new numbers.
> - **`vector` answers** for forces, velocities, displacements and momenta (`<3, -4> m/s` or `3i - 4j`), with `units`.
> - `formula` for symbolic answers ("find a in terms of m, g and θ").
> - ` ```fbd ` / ` ```vectors ` blocks (AUTHORING.md §2.1) for free-body diagrams and vector addition (3D vectors and
>   `A x B` for torque), ` ```projectile ` for 2D motion, and ` ```graph ` blocks with sliders for x–t, v–t and a–t
>   graphs, plus data lines with `fit linear` for lab analysis. Use `figure` SVGs only for scenes these can't draw
>   (ramps, pulleys).
> - `formulas` sheets per unit that match the equation sheet my exams allow (check the syllabus).
>
> Each worked example follows the same steps:
> 1. sketch;
> 2. free-body diagram;
> 3. pick axes;
> 4. Newton's laws or conservation;
> 5. solve symbols first;
> 6. plug in numbers with units;
> 7. check that the size and units make sense.
