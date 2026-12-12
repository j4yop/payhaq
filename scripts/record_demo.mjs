/**
 * Record a short PayHaq demo for the submission.
 *
 * Usage:
 *   node scripts/record_demo.mjs http://127.0.0.1:7861 artifacts/video
 *
 * The script drives the real Gradio app, so the recording cannot show a
 * pre-rendered answer. Playwright writes a .webm; ffmpeg turns it into the
 * final MP4 with titles and voiceover.
 */

import { chromium } from "playwright";
import fs from "node:fs";

const url = process.argv[2] || "http://127.0.0.1:7861";
const outDir = process.argv[3] || "artifacts/video";

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    recordVideo: { dir: outDir, size: { width: 1280, height: 800 } },
  });
  const page = await context.newPage();
  const video = page.video();

  await page.goto(url, { waitUntil: "networkidle" });
  await page.waitForTimeout(3500);

  // Show the PF finding.
  await page.evaluate(() => window.scrollTo({ top: 760, behavior: "smooth" }));
  await page.waitForTimeout(3500);
  await page.evaluate(() => window.scrollTo({ top: 1050, behavior: "smooth" }));
  await page.waitForTimeout(2500);

  // Show the letter and evidence pack.
  await page.evaluate(() => window.scrollTo({ top: 1450, behavior: "smooth" }));
  await page.waitForTimeout(3000);
  await page.evaluate(() => window.scrollTo({ top: 1900, behavior: "smooth" }));
  await page.waitForTimeout(2500);

  // Clean payslip in Hindi: no finding.
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: "smooth" }));
  await page.waitForTimeout(1500);
  await page.getByRole("combobox", { name: "Sample payslip" }).click();
  await page.getByRole("option", { name: "clean_payslip.json" }).click();
  await page.getByText("हिंदी", { exact: true }).click();
  await page.getByRole("button", { name: "Audit payslip" }).click();
  await page.waitForTimeout(2500);
  await page.evaluate(() => window.scrollTo({ top: 600, behavior: "smooth" }));
  await page.waitForTimeout(3500);

  const videoPath = await video.path();
  await context.close();
  await browser.close();
  console.log(videoPath);
})();
