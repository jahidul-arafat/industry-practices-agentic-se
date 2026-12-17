// Week 1 hello check for Node.js. Run: node hello/hello.js

const MINIMUM_MAJOR = 20;
const major = Number(process.versions.node.split(".")[0]);

if (major < MINIMUM_MAJOR) {
  console.log(`FAIL: Node.js ${process.version} is too old. Need 20 or newer.`);
  process.exit(1);
}

console.log(`Hello from Node.js ${process.version} on ${process.platform}.`);
console.log("OK");
