// Reads every question file. Returns {name: [{objective, question, correct, wrong, explanation, role?}]}
const fs = require("fs");
const path = require("path");

const dir = path.join(__dirname, "..", "questions");
const read = (file) => JSON.parse(fs.readFileSync(path.join(dir, file), "utf8"));

module.exports = function load() {
  const exams = { easy: read("easy.json"), medium: read("medium.json"), hard: read("hard.json") };
  for (let n = 1; n <= 10; n++) {
    const { roles, questions } = read(`test-${String(n).padStart(2, "0")}.json`);
    exams[`t${n}`] = questions.map((q) => {
      const role = roles.find((r) => r.title === q.role);
      if (!role) throw new Error(`test ${n}: unknown role "${q.role}"`);
      return { ...q, role };
    });
  }
  return exams;
};
