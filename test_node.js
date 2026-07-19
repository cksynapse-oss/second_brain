const path = require('path');
const nodeModulesPath = '/Applications/Antigravity.app/Contents/Resources/app.asar.unpacked/node_modules';
module.paths.push(nodeModulesPath);

try {
  const puppeteer = require('puppeteer-core');
  console.log('Successfully loaded puppeteer-core!');
  console.log('WS URL from env:', process.env.AGY_BROWSER_WS_URL);
} catch (err) {
  console.error('Failed to load puppeteer-core:', err.message);
}
