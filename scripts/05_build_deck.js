const pptxgen = require("pptxgenjs");
const path = require("path");
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";

const ROOT = path.resolve(__dirname, "..");
const CHARTS = path.join(ROOT, "charts");
const DECK = path.join(ROOT, "deck");

const NAVY = "0F172A", DARK = "1E293B", CYAN = "06B6D4", PURPLE = "8B5CF6";
const GREEN = "10B981", AMBER = "F59E0B", WHITE = "F8FAFC", MUTED = "94A3B8";
const RED = "EF4444", GRID = "334155";
const shadow = () => ({ type: "outer", blur: 4, offset: 2, angle: 135, color: "000000", opacity: 0.2 });

// ===== SLIDE 1: TITLE =====
let s1 = pres.addSlide();
s1.background = { color: NAVY };
s1.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.06, h: 5.625, fill: { color: CYAN } });

s1.addText("KUBERNETES\nENGINEERING\nBENCHMARK", {
  x: 0.7, y: 0.6, w: 5.5, h: 2.5,
  fontSize: 40, fontFace: "Arial Black", color: WHITE, bold: true, lineSpacingMultiple: 1.05
});

s1.addText("Measuring Navigara's 5 dimensions from a public repo\nusing the GitHub REST API and Python.", {
  x: 0.7, y: 3.2, w: 5.5, h: 0.7,
  fontSize: 13, fontFace: "Calibri", color: MUTED
});

// 5 dimensions pill
const dims = [
  { label: "Output", color: GREEN },
  { label: "Quality", color: CYAN },
  { label: "Velocity", color: PURPLE },
  { label: "Alignment", color: AMBER },
  { label: "AI Impact", color: RED },
];
dims.forEach((d, i) => {
  const x = 0.7 + i * 1.7;
  s1.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x, y: 4.1, w: 1.5, h: 0.4, fill: { color: DARK }, rectRadius: 0.05 });
  s1.addShape(pres.shapes.RECTANGLE, { x: x, y: 4.1, w: 1.5, h: 0.04, fill: { color: d.color } });
  s1.addText(d.label, { x: x, y: 4.12, w: 1.5, h: 0.38, fontSize: 10, fontFace: "Calibri", color: d.color, bold: true, align: "center", valign: "middle" });
});

s1.addText("Prepared by Theo  •  kubernetes/kubernetes  •  185 PRs, 100 commits, 20 releases", {
  x: 0.7, y: 4.8, w: 8, h: 0.3, fontSize: 9, fontFace: "Calibri", color: MUTED
});


// ===== SLIDE 2: ARCHITECTURE =====
let s2 = pres.addSlide();
s2.background = { color: NAVY };
s2.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: PURPLE } });
s2.addText("BENCHMARK PIPELINE", {
  x: 0.5, y: 0.15, w: 9, h: 0.45,
  fontSize: 22, fontFace: "Arial Black", color: WHITE, bold: true
});
s2.addImage({ path: path.join(CHARTS, "00_pipeline.png"), x: 0.1, y: 0.65, w: 9.8, h: 4.7 });


// ===== SLIDE 3: CODING OUTPUT =====
let s3 = pres.addSlide();
s3.background = { color: NAVY };
s3.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: GREEN } });

s3.addText([
  { text: "1 ", options: { fontSize: 22, color: GREEN } },
  { text: "CODING OUTPUT", options: { fontSize: 22, color: WHITE } },
], { x: 0.5, y: 0.15, w: 9, h: 0.45, fontFace: "Arial Black", bold: true });

s3.addImage({ path: path.join(CHARTS, "01_output.png"), x: 0.3, y: 0.75, w: 5.5, h: 2.8 });

// Right insight
s3.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 0.75, w: 3.6, h: 2.8, fill: { color: DARK }, shadow: shadow() });
s3.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 0.75, w: 0.05, h: 2.8, fill: { color: GREEN } });

s3.addText([
  { text: "185 PRs merged\n", options: { fontSize: 20, bold: true, color: GREEN } },
  { text: "\n", options: { fontSize: 6 } },
  { text: "53% ship within a week.\n26% take over a month.\n\n", options: { fontSize: 12, color: WHITE } },
  { text: "This tells you ", options: { fontSize: 11, color: MUTED } },
  { text: "how much", options: { fontSize: 11, color: GREEN, bold: true } },
  { text: " code moves.\n\nBut not ", options: { fontSize: 11, color: MUTED } },
  { text: "whether it matters.", options: { fontSize: 11, color: AMBER, bold: true } },
], { x: 6.35, y: 0.9, w: 3.2, h: 2.4, fontFace: "Calibri" });

// Bottom
s3.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.8, w: 9.4, h: 1.5, fill: { color: DARK }, shadow: shadow() });
s3.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.8, w: 9.4, h: 0.04, fill: { color: GREEN } });
s3.addText([
  { text: "What a CTO asks: ", options: { fontSize: 11, bold: true, color: GREEN } },
  { text: '"We merged 185 PRs this month. Is that good? Is it better than last month? Are we speeding up or slowing down?" Open-source tools can count activity. The harder question is whether that activity is ', options: { fontSize: 10, color: WHITE } },
  { text: "productive", options: { fontSize: 10, color: GREEN, bold: true } },
  { text: " — did it move the product forward, or just create volume?", options: { fontSize: 10, color: WHITE } },
], { x: 0.5, y: 3.95, w: 9.0, h: 1.2, fontFace: "Calibri" });


// ===== SLIDE 4: QUALITY =====
let s4 = pres.addSlide();
s4.background = { color: NAVY };
s4.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: CYAN } });

s4.addText([
  { text: "2 ", options: { fontSize: 22, color: CYAN } },
  { text: "QUALITY", options: { fontSize: 22, color: WHITE } },
], { x: 0.5, y: 0.15, w: 9, h: 0.45, fontFace: "Arial Black", bold: true });

s4.addImage({ path: path.join(CHARTS, "02_quality.png"), x: 0.3, y: 0.75, w: 5.5, h: 2.8 });

s4.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 0.75, w: 3.6, h: 2.8, fill: { color: DARK }, shadow: shadow() });
s4.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 0.75, w: 0.05, h: 2.8, fill: { color: CYAN } });

s4.addText([
  { text: "What does this tell us?\n", options: { fontSize: 16, bold: true, color: CYAN } },
  { text: "\n", options: { fontSize: 6 } },
  { text: "29% merge same day.\n26% take 30+ days.\n\n", options: { fontSize: 12, color: WHITE } },
  { text: "But is a fast merge a clean fix or a rubber stamp? Is a slow merge thorough review or a forgotten PR?\n\n", options: { fontSize: 10, color: AMBER } },
  { text: "Lead time alone can't answer that. You need to know what the code actually does.", options: { fontSize: 10, color: MUTED } },
], { x: 6.35, y: 0.9, w: 3.2, h: 2.4, fontFace: "Calibri" });

s4.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.8, w: 9.4, h: 1.5, fill: { color: DARK }, shadow: shadow() });
s4.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.8, w: 9.4, h: 0.04, fill: { color: CYAN } });
s4.addText([
  { text: "What a CTO asks: ", options: { fontSize: 11, bold: true, color: CYAN } },
  { text: '"Is the code getting better or worse? Are reviews catching bugs before production?" Time-to-merge shows the shape of the process, but it can\'t distinguish a fast, high-quality review from no review at all. That requires understanding the ', options: { fontSize: 10, color: WHITE } },
  { text: "intent and impact", options: { fontSize: 10, color: CYAN, bold: true } },
  { text: " of each change.", options: { fontSize: 10, color: WHITE } },
], { x: 0.5, y: 3.95, w: 9.0, h: 1.2, fontFace: "Calibri" });


// ===== SLIDE 5: VELOCITY =====
let s5 = pres.addSlide();
s5.background = { color: NAVY };
s5.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: PURPLE } });

s5.addText([
  { text: "3 ", options: { fontSize: 22, color: PURPLE } },
  { text: "VELOCITY", options: { fontSize: 22, color: WHITE } },
  { text: "  (code complexity)", options: { fontSize: 14, color: MUTED } },
], { x: 0.5, y: 0.15, w: 9, h: 0.45, fontFace: "Arial Black", bold: true });

s5.addImage({ path: path.join(CHARTS, "03_velocity.png"), x: 0.3, y: 0.75, w: 5.5, h: 2.8 });

s5.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 0.75, w: 3.6, h: 2.8, fill: { color: DARK }, shadow: shadow() });
s5.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 0.75, w: 0.05, h: 2.8, fill: { color: PURPLE } });

s5.addText([
  { text: "Who drives the work?\n", options: { fontSize: 16, bold: true, color: PURPLE } },
  { text: "\n", options: { fontSize: 6 } },
  { text: "42% of commits are bots.\n5 humans account for most of the rest.\n\n", options: { fontSize: 11, color: WHITE } },
  { text: "Contributor concentration shows ", options: { fontSize: 10, color: MUTED } },
  { text: "who", options: { fontSize: 10, color: PURPLE, bold: true } },
  { text: " is doing the work.\n\nBut not the ", options: { fontSize: 10, color: MUTED } },
  { text: "difficulty", options: { fontSize: 10, color: AMBER, bold: true } },
  { text: " of that work.", options: { fontSize: 10, color: MUTED } },
], { x: 6.35, y: 0.9, w: 3.2, h: 2.4, fontFace: "Calibri" });

s5.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.8, w: 9.4, h: 1.5, fill: { color: DARK }, shadow: shadow() });
s5.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.8, w: 9.4, h: 0.04, fill: { color: PURPLE } });
s5.addText([
  { text: "What a CTO asks: ", options: { fontSize: 11, bold: true, color: PURPLE } },
  { text: '"Is this team doing hard work or easy work? Did we ship a major architectural change, or 50 one-line config updates?" Velocity in Navigara\'s sense means ', options: { fontSize: 10, color: WHITE } },
  { text: "code difficulty", options: { fontSize: 10, color: PURPLE, bold: true } },
  { text: " — how complex and impactful each change is. You can't infer that from commit counts.", options: { fontSize: 10, color: WHITE } },
], { x: 0.5, y: 3.95, w: 9.0, h: 1.2, fontFace: "Calibri" });


// ===== SLIDE 6: ALIGNMENT + AI IMPACT (the gap) =====
let s6 = pres.addSlide();
s6.background = { color: NAVY };
s6.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: AMBER } });

s6.addText([
  { text: "4 ", options: { fontSize: 22, color: AMBER } },
  { text: "ALIGNMENT   ", options: { fontSize: 22, color: WHITE } },
  { text: "+   ", options: { fontSize: 22, color: MUTED } },
  { text: "5 ", options: { fontSize: 22, color: RED } },
  { text: "AI IMPACT", options: { fontSize: 22, color: WHITE } },
], { x: 0.5, y: 0.15, w: 9, h: 0.45, fontFace: "Arial Black", bold: true });

s6.addImage({ path: path.join(CHARTS, "04_alignment.png"), x: 0.15, y: 0.75, w: 4.85, h: 2.4 });
s6.addImage({ path: path.join(CHARTS, "05_ai_impact.png"), x: 5.05, y: 0.75, w: 4.85, h: 2.4 });

// Bottom
s6.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.4, w: 9.4, h: 2.0, fill: { color: DARK }, shadow: shadow() });
s6.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 3.4, w: 9.4, h: 0.04, fill: { color: AMBER } });

s6.addText([
  { text: "These are the dimensions that matter most — and they're invisible to open-source tools.\n\n", options: { fontSize: 12, bold: true, color: AMBER } },
  { text: "Alignment", options: { fontSize: 11, color: AMBER, bold: true } },
  { text: " requires mapping code changes to business priorities. Are engineers building what the roadmap says matters? Or is effort scattered across unrelated work? This needs context no API provides.\n\n", options: { fontSize: 10, color: WHITE } },
  { text: "AI Impact", options: { fontSize: 11, color: RED, bold: true } },
  { text: " requires before-and-after baselines. Every company adopted Copilot. But without tracking which commits used AI and measuring quality/speed differences, leaders can't separate real gains from noise.", options: { fontSize: 10, color: WHITE } },
], { x: 0.5, y: 3.55, w: 9.0, h: 1.7, fontFace: "Calibri" });


// ===== SLIDE 7: NAVIGARA FILLS THE GAP =====
let s7 = pres.addSlide();
s7.background = { color: NAVY };
s7.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: CYAN } });

s7.addText("FROM RAW METRICS TO LEADERSHIP CLARITY", {
  x: 0.5, y: 0.2, w: 9, h: 0.5,
  fontSize: 22, fontFace: "Arial Black", color: WHITE, bold: true
});

s7.addText("What I built tells you WHAT happened. Navigara tells you WHY it matters.", {
  x: 0.5, y: 0.7, w: 9, h: 0.35,
  fontSize: 12, fontFace: "Calibri", color: MUTED, italic: true
});

const signals = [
  { title: "DIRECTION", color: CYAN,
    desc: "Is engineering effort aligned with business goals?",
    detail: "Raw metrics show activity. Navigara connects that activity to strategic priorities — so a CTO can see whether the team is building what matters, not just building." },
  { title: "PROOF", color: GREEN,
    desc: "Are teams and vendors delivering real value?",
    detail: "Open-source tools count commits and PRs. Navigara evaluates each commit for intent, ownership, and impact — turning activity into objective performance signals." },
  { title: "REPORTING", color: PURPLE,
    desc: "Is AI actually helping or just adding noise?",
    detail: "Everyone adopted Copilot. But without before-and-after baselines, leaders can't tell if AI is accelerating delivery or just increasing volume. Navigara measures the difference." },
];

signals.forEach((s, i) => {
  const x = 0.3 + i * 3.2;
  s7.addShape(pres.shapes.RECTANGLE, { x: x, y: 1.2, w: 3.0, h: 3.0, fill: { color: DARK }, shadow: shadow() });
  s7.addShape(pres.shapes.RECTANGLE, { x: x, y: 1.2, w: 3.0, h: 0.05, fill: { color: s.color } });
  s7.addText(s.title, { x: x+0.15, y: 1.4, w: 2.7, h: 0.35, fontSize: 16, fontFace: "Arial Black", color: s.color, bold: true });
  s7.addText(s.desc, { x: x+0.15, y: 1.8, w: 2.7, h: 0.5, fontSize: 11, fontFace: "Calibri", color: WHITE, bold: true });
  s7.addText(s.detail, { x: x+0.15, y: 2.4, w: 2.7, h: 1.6, fontSize: 10, fontFace: "Calibri", color: MUTED });
});

s7.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 4.5, w: 9.4, h: 0.85, fill: { color: DARK }, shadow: shadow() });
s7.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 4.5, w: 0.05, h: 0.85, fill: { color: AMBER } });
s7.addText([
  { text: "The gap: ", options: { fontSize: 11, color: AMBER, bold: true } },
  { text: "Engineering teams have never shipped more code. But most leaders still can't answer the questions that matter: Did output scale with headcount? Are vendors creating leverage or waste? Is AI accelerating delivery or just increasing activity? ", options: { fontSize: 10, color: WHITE } },
  { text: "Navigara closes that gap.", options: { fontSize: 10, color: CYAN, bold: true } },
], { x: 0.55, y: 4.6, w: 8.95, h: 0.65, fontFace: "Calibri" });


// ===== SLIDE 8: SOCIAL PROOF =====
let s8 = pres.addSlide();
s8.background = { color: NAVY };
s8.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.05, fill: { color: CYAN } });

s8.addText("WHAT LEADERS ARE SAYING", {
  x: 0.5, y: 0.25, w: 9, h: 0.45,
  fontSize: 22, fontFace: "Arial Black", color: WHITE, bold: true
});

// Customer quote
s8.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 1.0, w: 9.4, h: 1.6, fill: { color: DARK }, shadow: shadow() });
s8.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 1.0, w: 0.06, h: 1.6, fill: { color: GREEN } });
s8.addText("GTO WIZARD", { x: 0.6, y: 1.1, w: 2.5, h: 0.35, fontSize: 14, fontFace: "Arial Black", color: GREEN });
s8.addText('"Navigara brought a new layer of trust into our engineering organization. We used to rely on meetings and opinions about progress. Now we use facts."', {
  x: 2.8, y: 1.1, w: 6.6, h: 0.7, fontSize: 12, fontFace: "Calibri", color: WHITE, italic: true
});
s8.addText("— Viktor Stiskala, CTO", { x: 2.8, y: 1.85, w: 6.6, h: 0.3, fontSize: 10, fontFace: "Calibri", color: AMBER });

// Investor quote
s8.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 2.85, w: 9.4, h: 1.6, fill: { color: DARK }, shadow: shadow() });
s8.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 2.85, w: 0.06, h: 1.6, fill: { color: PURPLE } });
s8.addText("INOVO VC", { x: 0.6, y: 2.95, w: 2.5, h: 0.35, fontSize: 14, fontFace: "Arial Black", color: PURPLE });
s8.addText('"Navigara tackles one of the hardest problems in the AI economy: separating real performance gains from noise. They built a system that treats engineering like a measurable discipline, not a matter of opinion."', {
  x: 2.8, y: 2.95, w: 6.6, h: 0.7, fontSize: 12, fontFace: "Calibri", color: WHITE, italic: true
});
s8.addText("— Matt Małysz, Partner at Inovo VC (Lead Investor, $2.5M Seed)", {
  x: 2.8, y: 3.7, w: 6.6, h: 0.3, fontSize: 10, fontFace: "Calibri", color: AMBER
});

// Facts bar
s8.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 4.7, w: 9.4, h: 0.7, fill: { color: DARK }, shadow: shadow() });
s8.addShape(pres.shapes.RECTANGLE, { x: 0.3, y: 4.7, w: 9.4, h: 0.04, fill: { color: CYAN } });

const facts = [
  { label: "$2.5M seed", sub: "Inovo VC + Rockaway + QQ Capital" },
  { label: "$1M ARR", sub: "before official launch" },
  { label: "Private cloud", sub: "read-only, zero code retention" },
  { label: "SF + Prague", sub: "global" },
];
facts.forEach((f, i) => {
  const x = 0.5 + i * 2.35;
  s8.addText(f.label, { x: x, y: 4.78, w: 2.1, h: 0.3, fontSize: 13, fontFace: "Arial Black", color: CYAN, bold: true });
  s8.addText(f.sub, { x: x, y: 5.05, w: 2.1, h: 0.25, fontSize: 9, fontFace: "Calibri", color: MUTED });
});


const outPath = path.join(DECK, "k8s_benchmark_v3.pptx");
pres.writeFile({ fileName: outPath }).then(() => {
  console.log("Saved to " + outPath);
}).catch(err => console.error(err));
