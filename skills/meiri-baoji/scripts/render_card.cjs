// Draws a card page made by the Python scripts here: HTML on stdin, PNG to <out.png>, with the Cloud Computer's
// toolbox renderer (takumi through /opt/opentag/pi/render.cjs). Exits 3 when this computer has no toolbox.
// usage: node render_card.cjs <out.png> <width> [height]   (no height: the content's height)
"use strict";
const fs = require("node:fs");

let render;
try {
  render = require("/opt/opentag/pi/render.cjs");
} catch {
  process.exit(3);
}
const [out, width, height] = process.argv.slice(2);
(async () => {
  const page = fs.readFileSync(0, "utf8");
  // scale 1: the pages are laid out in the card's own pixels (1080 wide for a check-in card).
  const size = { width: Number(width), scale: 1, ...(Number(height) > 0 ? { height: Number(height) } : {}) };
  fs.writeFileSync(out, await render.htmlToPng(page, size));
})().catch((error) => {
  console.error(error?.stack ?? String(error));
  process.exit(1);
});
