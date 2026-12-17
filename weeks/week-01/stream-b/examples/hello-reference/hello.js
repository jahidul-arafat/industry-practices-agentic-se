// Week 1 hello check for Node.js. Run: node hello/hello.js

const MINIMUM_MAJOR = 20;

function isSupported(major) {
  return Number(major) >= MINIMUM_MAJOR;
}

function main() {
  const major = process.versions.node.split(".")[0];
  if (!isSupported(major)) {
    console.log(`FAIL: Node.js ${process.version} is too old. Need 20 or newer.`);
    return 1;
  }
  console.log(`Hello from Node.js ${process.version} on ${process.platform}.`);
  console.log("OK");
  return 0;
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = { isSupported };
