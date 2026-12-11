// Checks the question files. Exits with an error if an exam is malformed.
const load = require("./load");

const SHORT = { 1: 5, 2: 7, 3: 5, 4: 7, 5: 5, 6: 6 }; // Easy, Medium, Hard
const FULL = { 1: 10, 2: 14, 3: 10, 4: 13, 5: 11, 6: 12 }; // tests 6 to 10 together
const OBJECTIVES = ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3", "2.4", "3.1", "3.2", "3.3", "4.1",
  "4.2", "4.3", "4.4", "5.1", "5.2", "5.3", "5.4", "6.1", "6.2", "6.3"];
const exams = load();
const problems = [];
const seen = new Set();

const split = (name, questions, want) => {
  for (const [d, n] of Object.entries(want)) {
    const have = questions.filter((q) => q.objective[0] === d).length;
    if (have !== n) problems.push(`${name}: domain ${d} has ${have} questions, expected ${n}`);
  }
};

for (const [name, questions] of Object.entries(exams)) {
  let longest = 0;
  questions.forEach((q, i) => {
    const where = `${name} #${i + 1}`;
    const options = [...q.correct, ...q.wrong];
    const shape = `${q.correct.length}+${q.wrong.length}`;
    if (!OBJECTIVES.includes(q.objective)) problems.push(`${where}: unknown objective ${q.objective}`);
    if (shape !== "1+3" && shape !== "2+3") problems.push(`${where}: needs 1 or 2 correct and 3 wrong answers`);
    if (new Set(options).size !== options.length) problems.push(`${where}: repeated answer`);
    if (!q.question || !q.explanation) problems.push(`${where}: missing question or explanation`);
    if (/\b(first|second|third|fourth|last) (option|choice)\b|\boption [A-E]\b/i.test(q.explanation))
      problems.push(`${where}: explanation refers to an option by position, but options are shuffled`);
    if (seen.has(q.question)) problems.push(`${where}: repeated question`);
    seen.add(q.question);
    if (q.correct.length === 1 && q.wrong.every((w) => w.length < q.correct[0].length)) longest++;
  });
  // If the right answer is usually the longest, people can guess without reading.
  console.log(`${name}: ${questions.length} questions, right answer is the longest in ${longest}`);
  if (name.startsWith("t") && questions.length !== 14) problems.push(`${name}: needs 14 questions`);
}
for (const name of ["easy", "medium", "hard"]) split(name, exams[name], SHORT);
split("full exam", [6, 7, 8, 9, 10].flatMap((n) => exams[`t${n}`]), FULL);

if (problems.length) {
  console.error(problems.join("\n"));
  process.exit(1);
}
console.log(`All checks passed: ${seen.size} questions`);
