// One dot for each night, and the band of what is usual.
const kind = new URLSearchParams(location.search).get("show") ?? "slide";
const element = (id) => document.getElementById(id);
const TITLES = { slide: "a slow slide", step: "a sudden step", model: "a new model" };
const LEFT = 110, RIGHT = 60, TOP = 76, BOTTOM = 60, LOWEST = 65;

function draw(svg, found) {
  const width = svg.clientWidth;
  const height = innerHeight - svg.getBoundingClientRect().top - 24;
  const last = found.percent.length;
  const x = (night) => LEFT + ((night - 1) / (last - 1)) * (width - LEFT - RIGHT);
  const y = (share) =>
    height - BOTTOM - ((share - LOWEST) / (100 - LOWEST)) * (height - TOP - BOTTOM);
  const changed = found.models.findIndex((model) => model !== found.models[0]) + 1;
  const end = changed ? x(changed - 0.5) : x(last);

  const parts = [70, 80, 90, 100].map((share) =>
    `<line class="grid" x1="${LEFT}" x2="${x(last)}" y1="${y(share)}" y2="${y(share)}"/>
     <text x="${LEFT - 14}" y="${y(share) + 11}" text-anchor="end">${share} %</text>`);
  parts.push(`<rect class="band" x="${x(1)}" width="${end - x(1)}"
    y="${y(Math.min(100, 2 * found.middle - found.low))}"
    height="${y(found.low) - y(Math.min(100, 2 * found.middle - found.low))}"/>
    <line class="middle" x1="${x(1)}" x2="${end}" y1="${y(found.middle)}" y2="${y(found.middle)}"/>
    <text x="${x(1) + 10}" y="${y(found.low) + 38}">usual, weeks 1 to 4</text>`);
  parts.push(`<polyline class="path"
    points="${found.percent.map((share, i) => `${x(i + 1)},${y(share)}`).join(" ")}"/>`);
  parts.push(...found.percent.map((share, i) => {
    const low = share < found.low && !(changed && i + 1 >= changed);
    return `<circle class="night ${low ? "low" : ""}" cx="${x(i + 1)}" cy="${y(share)}" r="9"/>`;
  }));
  parts.push(...[1, 14, 28, 42, 56].map((night) =>
    `<text x="${x(night)}" y="${height - 10}" text-anchor="middle">${night === 1 ? "night 1" : night}</text>`));

  const alarm = Math.min(...found.sudden, ...found.slow);
  const said = changed ? [changed, "new model: a new usual"] : [alarm, `night ${alarm}: the rule rings`];
  parts.push(`<line class="mark" x1="${x(said[0])}" x2="${x(said[0])}" y1="${TOP - 50}" y2="${height - BOTTOM}"/>
    <text class="said" x="${x(said[0]) - 14}" y="${TOP - 26}" text-anchor="end">${said[1]}</text>`);
  svg.setAttribute("height", height);
  svg.innerHTML = parts.join("");
}

const found = await (await fetch(kind)).json();
const words = (nights) => (nights.length ? `rings on night ${nights[0]}` : "stays quiet");
element("title").textContent = `Live quality: ${TITLES[kind]}`;
element("about").textContent = "good answers of 60 a night · made-up nights";
element("found").textContent = kind === "model"
  ? "13 nights with the new model: not enough to know what is usual"
  : `sudden rule: ${words(found.sudden)} · slow rule: ${words(found.slow)}`;
const redraw = () => draw(element("chart"), found);
redraw();
addEventListener("resize", redraw);
