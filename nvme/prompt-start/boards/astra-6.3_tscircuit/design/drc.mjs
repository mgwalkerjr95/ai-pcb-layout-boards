import { readFileSync, writeFileSync } from "node:fs";
import { runAllChecks } from "@tscircuit/checks";
const file = "output/adapter.circuit.json";
const board = JSON.parse(readFileSync(file));
const issues = await runAllChecks(
  board.filter((e) => !/_error$|_warning$/.test(e.type)),
);
writeFileSync("debug/linked-drc.json", JSON.stringify(issues, null, 2));
console.log(
  issues.reduce((a, b) => {
    a[b.type] = (a[b.type] ?? 0) + 1;
    return a;
  }, {}),
);
console.log(
  issues
    .filter((i) => i.type.endsWith("_error"))
    .slice(0, 6)
    .map((i) => i.message),
);
if (issues.some((i) => i.type.endsWith("_error"))) process.exitCode = 1;
