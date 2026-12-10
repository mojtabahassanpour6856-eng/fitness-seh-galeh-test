// Chromium 92 compatibility baseline: Puppeteer 10.0.0 ships Chromium 92.
// Re-run after fixing the checkout ref expression in the workflow.
// Compatibility smoke test intentionally uses the legacy Chromium 92 engine.
const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage'],
  });
  try {
    const version = await browser.version();
    console.log('LEGACY_BROWSER_VERSION ' + version);
    if (!/Chrome\/92\./.test(version)) {
      throw new Error('Expected the pinned Chromium 92 build; got ' + version);
    }

    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));

    await page.setViewport({ width: 375, height: 812, deviceScaleFactor: 1 });
    await page.goto('http://127.0.0.1:4173/', { waitUntil: 'networkidle2', timeout: 60000 });
    await page.waitForSelector('h1', { visible: true, timeout: 20000 });
    await page.waitForFunction(() => {
      const images = Array.from(document.querySelectorAll('.fsg-role-image-frame img'));
      return images.length === 2 && images.every((img) => img.complete && img.naturalWidth > 0 && img.naturalHeight > 0);
    }, { timeout: 20000 });

    const title = await page.$eval('h1', (node) => node.textContent || '');
    if (!title.includes('باشگاه فیتنس سه‌قلعه')) {
      throw new Error('Brand heading did not render in Chrome 92: ' + title);
    }

    const measurements = [];
    for (const width of [360, 375, 390, 412]) {
      await page.setViewport({ width, height: 812, deviceScaleFactor: 1 });
      await page.waitForTimeout(100);
      const result = await page.evaluate(() => {
        const frames = Array.from(document.querySelectorAll('.fsg-role-image-frame')).map((node) => {
          const rect = node.getBoundingClientRect();
          const style = getComputedStyle(node);
          return {
            width: Math.round(rect.width),
            height: Math.round(rect.height),
            display: style.display,
          };
        });
        return {
          frames,
          images: Array.from(document.querySelectorAll('.fsg-role-image-frame img')).map((img) => {
            const rect = img.getBoundingClientRect();
            return {
              alt: img.alt,
              naturalWidth: img.naturalWidth,
              naturalHeight: img.naturalHeight,
              renderedWidth: Math.round(rect.width),
              renderedHeight: Math.round(rect.height),
              complete: img.complete,
            };
          }),
          clientWidth: document.documentElement.clientWidth,
          scrollWidth: document.documentElement.scrollWidth,
        };
      });
      if (result.frames.length !== 2 || result.frames.some((frame) => frame.width !== 68 || frame.height !== 68)) {
        throw new Error('Role-card geometry mismatch at ' + width + 'px: ' + JSON.stringify(result));
      }
      if (result.images.length !== 2 || result.images.some((img) => !img.complete || img.naturalWidth <= 0 || img.naturalHeight <= 0)) {
        throw new Error('Role-card image failed to load at ' + width + 'px: ' + JSON.stringify(result.images));
      }
      if (result.scrollWidth > result.clientWidth + 1) {
        throw new Error('Horizontal overflow at ' + width + 'px: ' + JSON.stringify(result));
      }
      measurements.push({ viewport: width, ...result });
    }

    const traineeButton = await page.$x("//button[contains(., 'ورود شاگردان')]");
    if (!traineeButton.length) throw new Error('Trainee entry button was not found.');
    await traineeButton[0].click();
    await page.waitForFunction(() => location.hash === '#trainee-login', { timeout: 10000 });
    const traineeHeading = await page.$eval('h1, h2, h3', (node) => node.textContent || '');
    if (!traineeHeading.includes('ورود شاگردان')) {
      throw new Error('Trainee login screen did not render: ' + traineeHeading);
    }
    if (errors.length) throw new Error('Chrome 92 runtime errors: ' + JSON.stringify(errors));

    console.log('CHROME92_MOBILE_GEOMETRY ' + JSON.stringify(measurements));
    console.log('PASS: Chrome 92 rendered Auth V2, preserved both mobile image frames, avoided horizontal overflow, and navigated to trainee login without runtime errors.');
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
