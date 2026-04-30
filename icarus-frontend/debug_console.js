const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ headless: 'new' });
  const page = await browser.newPage();
  
  // Listen for console logs
  page.on('console', msg => console.log('PAGE LOG:', msg.text()));
  
  // Listen for uncaught exceptions within the page
  page.on('pageerror', error => {
    console.error('PAGE ERROR:', error.message);
  });
  
  // Navigate to the Data page
  await page.goto('http://localhost:5173/data', { waitUntil: 'networkidle0' });
  
  await browser.close();
})();
