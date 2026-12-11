# Claude Associate Mock Exams

Timed practice for the **Claude Certified Associate – Foundations (CCAO-F)** exam, in a single web page. There is nothing to install and no account to create.

![Start page with two full exams and ten tests](docs/home.png)

## What you get

| | Questions | Time | What it's like |
|---|---|---|---|
| Tests 1 to 5 | 14 each | 24 min each | Long scenarios with a role, and extra questions on configuration and output evaluation |
| Tests 6 to 10 | 14 each | 24 min each | Long scenarios with a role, split by the official domain weights |
| Full exam 1 | 70 | 120 min | Tests 1 to 5 together |
| Full exam 2 | 70 | 120 min | Tests 6 to 10 together |
| Easy, Medium, Hard | 35 each | 60 min each | Shorter questions to warm up |

- 245 original scenario questions, each with an explanation
- Countdown timer, pause, flags and a review screen before you submit
- Score by domain, seconds per question and a filter for the questions you missed
- Questions and answers in a new order on every attempt
- Progress saved in your browser, so you can close the page and resume on the same device
- Reset one test, or all your progress, from the start page
- Works on phones and in dark mode

| During a test | After you submit |
|---|---|
| ![The role on the left, the question and its options on the right](docs/question.png) | ![Results page with the score by domain](docs/results.png) |

## Use it

Download `index.html` and open it in a browser.

To host your own copy with GitHub Pages, open **Settings → Pages** in your repository, choose **Deploy from a branch**, then select `main` and `/ (root)`.

## How it compares with the real exam

The questions follow version 1.1 of the [official exam guide](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946609/Claude_Certified_Associate_-_Foundations_Exam_Guide_Updated_Dec_7.pdf), in force since December 7, 2026.

| | Real exam | Each full practice exam |
|---|---|---|
| Questions | 70 (60 scored) | 70 |
| Time | 120 minutes | 120 minutes |
| Pass mark | Scaled 720 out of 1,000 | 85% suggested target |

The 85% target is only a goal for practice. There is no published percentage that equals a scaled 720, so a practice score does not predict your exam result.

| Domain | Official weight | Full exam 2 | Easy, Medium, Hard |
|---|---|---|---|
| Task Definition and Prompting | 15% | 10 | 5 |
| Output Evaluation and Quality Control | 20% | 14 | 7 |
| Capability, Model, and Context Selection | 15% | 10 | 5 |
| Workflow Design and Integration | 18% | 13 | 7 |
| Configuration and Knowledge Management | 15% | 11 | 5 |
| Responsible Use, Data Protection, and Governance | 17% | 12 | 6 |

## Change or add questions

The questions are in the `questions` folder, one file per test:

```json
{
  "objective": "2.2",
  "question": "The scenario and what is being asked",
  "correct": ["The right answer"],
  "wrong": ["A distractor", "A distractor", "A distractor"],
  "explanation": "Why the right answer is right and the tempting one is not"
}
```

In `test-01.json` to `test-10.json`, the file also lists `roles`, each with a `title` and a `context`, and every question names its `role`.

A "select two" question has two correct answers and three wrong ones. Don't refer to options by letter or position in an explanation, because their order changes on every attempt.

After editing, rebuild the page with [Node.js](https://nodejs.org):

```
npm run check    # question counts, domain weights and answer lengths
npm run build    # writes index.html
```

Tests 1 to 10 must keep 14 questions each. Full exam 2 and the three warm-ups must keep the domain split shown above.

`npm test` plays through every exam in a real browser. It needs Python with Playwright:

```
pip install playwright
playwright install chromium
```

## Project layout

```
index.html        The finished page, created by the build
questions/        The questions, one file per exam
src/              Page template: layout, styles and exam logic
scripts/          Build and question checks
tests/            Browser play-through and sync checks
docs/             Screenshots
```

## Disclaimer

This is an unofficial study aid. It is not affiliated with or endorsed by Anthropic, and it contains no real exam questions. The questions, explanations and code were written with Claude, so check anything important against the official guide. If you find a mistake, please open an issue.

## License

[MIT](LICENSE)
