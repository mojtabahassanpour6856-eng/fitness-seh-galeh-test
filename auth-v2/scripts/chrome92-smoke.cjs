// Chromium 92 compatibility baseline: Puppeteer 10.0.0 ships Chromium 92.
// Test both the standalone preview and the embedded bundle consumed by index.html.
const fs = require('node:fs');
const path = require('node:path');
const puppeteer = require('puppeteer');

(async () => {
  const embeddedBundle = path.resolve(__dirname, '../dist/assets/auth-v2.js');
  if (!fs.existsSync(embeddedBundle)) {
    throw new Error('The host app requires dist/assets/auth-v2.js, but the build did not emit it.');
  }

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
          return { width: Math.round(rect.width), height: Math.round(rect.height), display: style.display };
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
      if (result.images.length !== 2 || result.images.some((img) => !img.complete || img.naturalWidth <= 0 || img.naturalHeight <= 0 || img.renderedWidth !== 68 || img.renderedHeight !== 68)) {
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
      throw new Error('Standalone trainee login screen did not render: ' + traineeHeading);
    }

    // Serve the fixture from Vite preview itself so Chromium 92 loads the module
    // from a real HTTP document origin (setContent/about:blank can suppress module boot).
    const hostFixturePath = path.resolve(__dirname, '../dist/host-smoke.html');
    fs.writeFileSync(hostFixturePath, `<!doctype html>
      <html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
      <body style="margin:0;background:#09090b"><div id="authScreen" style="display:block;min-height:100vh"></div>
      <script type="module" src="./assets/auth-v2.js"></script></body></html>`);
    await page.goto('http://127.0.0.1:4173/host-smoke.html', { waitUntil: 'networkidle2', timeout: 60000 });
    try {
      await page.waitForFunction(() => {
        const shadow = document.getElementById('seh-auth-v2-host')?.shadowRoot;
        const images = shadow ? Array.from(shadow.querySelectorAll('.fsg-role-image-frame img')) : [];
        return !!shadow?.querySelector('h1') && images.length === 2 &&
          images.every((img) => img.complete && img.naturalWidth > 0 && img.naturalHeight > 0);
      }, { timeout: 20000 });
    } catch (error) {
      const diagnostic = await page.evaluate(() => ({
        url: location.href,
        hostExists: !!document.getElementById('seh-auth-v2-host'),
        shadowHtml: document.getElementById('seh-auth-v2-host')?.shadowRoot?.innerHTML?.slice(0, 1800) || '',
        authScreen: document.getElementById('authScreen')?.outerHTML?.slice(0, 1800) || ''
      }));
      throw new Error('Embedded host did not mount: ' + JSON.stringify(diagnostic) + '; ' + error.message);
    }

    const embedded = await page.evaluate(() => {
      const shadow = document.getElementById('seh-auth-v2-host').shadowRoot;
      const heading = shadow.querySelector('h1')?.textContent || '';
      const images = Array.from(shadow.querySelectorAll('.fsg-role-image-frame img')).map((img) => {
        const rect = img.getBoundingClientRect();
        return {
          alt: img.alt,
          naturalWidth: img.naturalWidth,
          naturalHeight: img.naturalHeight,
          renderedWidth: Math.round(rect.width),
          renderedHeight: Math.round(rect.height),
          complete: img.complete,
        };
      });
      return { heading, images };
    });
    if (!embedded.heading.includes('باشگاه فیتنس سه‌قلعه')) {
      throw new Error('Embedded host heading did not render: ' + JSON.stringify(embedded));
    }
    if (embedded.images.length !== 2 || embedded.images.some((img) =>
      !img.complete || img.naturalWidth <= 0 || img.naturalHeight <= 0 ||
      img.renderedWidth !== 68 || img.renderedHeight !== 68)) {
      throw new Error('Embedded host role images failed: ' + JSON.stringify(embedded.images));
    }

    await page.evaluate(() => {
      const shadow = document.getElementById('seh-auth-v2-host').shadowRoot;
      const button = Array.from(shadow.querySelectorAll('button')).find((node) => node.textContent.includes('ورود شاگردان'));
      if (!button) throw new Error('Embedded trainee entry button was not found.');
      button.click();
    });
    await page.waitForFunction(() => location.hash === '#trainee-login', { timeout: 10000 });
    const embeddedTraineeHeading = await page.evaluate(() =>
      document.getElementById('seh-auth-v2-host').shadowRoot.querySelector('h1, h2, h3')?.textContent || ''
    );
    if (!embeddedTraineeHeading.includes('ورود شاگردان')) {
      throw new Error('Embedded trainee login screen did not render: ' + embeddedTraineeHeading);
    }

    if (errors.length) throw new Error('Chrome 92 runtime errors: ' + JSON.stringify(errors));
    console.log('CHROME92_MOBILE_GEOMETRY ' + JSON.stringify(measurements));
    console.log('CHROME92_EMBEDDED_HOST ' + JSON.stringify(embedded));
    console.log('PASS: Chromium 92 passed standalone and real host-embedded Auth V2 bundle checks.');
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
