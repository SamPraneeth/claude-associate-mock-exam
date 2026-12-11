// Puts the question files into the page template and writes index.html.
const fs = require("fs");
const path = require("path");
const load = require("./load");

const root = path.join(__dirname, "..");
const exams = Object.entries(load()).map(([name, questions]) => {
  // The page uses compact rows: [objective, question, correct, wrong, explanation, [role, context]]
  const rows = questions.map((q) => {
    const row = [q.objective, q.question, q.correct, q.wrong, q.explanation];
    if (q.role) row.push([q.role.title, q.role.context]);
    return JSON.stringify(row);
  });
  return `"${name}":[\n${rows.join(",\n")}\n]`;
});

const data = `{${exams.join(",\n")}}`.replace(/</g, "\\u003c");
const template = fs.readFileSync(path.join(root, "src", "template.html"), "utf8");
fs.writeFileSync(path.join(root, "index.html"), template.replace("/*DATA*/", () => data));
console.log("Wrote index.html");
