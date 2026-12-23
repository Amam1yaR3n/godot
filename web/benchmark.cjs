// Run against a local Web release with Playwright installed.
// node web/benchmark.cjs http://127.0.0.1:8000/index.html [laps]
const { chromium } = require("playwright");

async function run() {
	const url = new URL(process.argv[2]);
	const laps = Number(process.argv[3] || 2);
	if (!Number.isInteger(laps) || laps < 1 || laps > 17) throw Error("Expected 1–17 laps");
	url.searchParams.set("benchmark", "1");
	url.searchParams.set("touch", "1");
	const browser = await chromium.launch({
		executablePath: process.env.CHROME_PATH,
		args: process.platform === "darwin" ? ["--use-gl=angle", "--use-angle=metal", "--enable-gpu"] : [],
	});
	try {
		const page = await browser.newPage({
			viewport: { width: 844, height: 390 }, deviceScaleFactor: 3,
			isMobile: true, hasTouch: true,
		});
		const session = await page.context().newCDPSession(page);
		await session.send("Emulation.setCPUThrottlingRate", { rate: 6 });
		// A physics step can precede Godot's _process callback. Record browser
		// frame intervals separately to distinguish that jitter from missed refreshes.
		await page.addInitScript(() => {
			let previous;
			let gaps = [];
			const frame = timestamp => {
				if (previous !== undefined && !document.hidden) gaps.push(timestamp - previous);
				previous = timestamp;
				requestAnimationFrame(frame);
			};
			document.addEventListener("visibilitychange", () => { previous = undefined; });
			const log = console.log.bind(console);
			console.log = (...args) => {
				if (args[0] === "MOBILE_START") requestAnimationFrame(frame);
				if (String(args[0]).startsWith("MOBILE_BENCHMARK ") && gaps.length) {
					gaps.sort((a, b) => a - b);
					log("DISPLAY " + JSON.stringify({ frames: gaps.length,
						p95_ms: Number(gaps[Math.ceil(0.95 * gaps.length) - 1].toFixed(1)),
						over_20_ms: gaps.filter(ms => ms > 20).length }));
					gaps = [];
				}
				log(...args);
			};
		});
		let completed = 0;
		let failed = false;
		page.on("console", message => {
			const text = message.text();
			if (text.startsWith("MOBILE_") || text.startsWith("OpenGL API") || text.startsWith("DISPLAY ")) console.log(text);
			if (message.type() === "error" || text.includes("INVALID_OPERATION")) {
				console.error(text);
				failed = true;
			}
			if (!text.startsWith("MOBILE_BENCHMARK {")) return;
			const stage = JSON.parse(text.slice("MOBILE_BENCHMARK ".length));
			if (stage.fps < 50 || stage.p95_ms > 20 || stage.pursuit === false || stage.visited_shop === false) failed = true;
			if (stage.stage === "shop") completed++;
		});
		page.on("pageerror", error => { console.error(error); failed = true; });
		// Offline run with a fresh local save. The embedded platform SDK is optional.
		await page.route("https://s1.hdslb.com/**/toy-sdk.js", route => route.fulfill({ body: "" }));
		await page.goto(url.toString());
		await page.locator("#play").tap();
		const end = Date.now() + 90000 + laps * 45000;
		while (completed < laps && Date.now() < end) await page.waitForTimeout(250);
		if (completed !== laps) throw Error("Benchmark timed out");
		if (failed) process.exitCode = 1;
	} finally {
		await browser.close();
	}
}

run().catch(error => { console.error(error); process.exitCode = 1; });
