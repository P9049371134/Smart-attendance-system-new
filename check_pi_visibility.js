// Simple browser automation script to check if Pi connection features are visible
const puppeteer = require('puppeteer');
const fs = require('fs');

async function checkPiFeatures() {
  let browser;
  try {
    console.log('🍓 Checking Pi Connection Features Visibility');
    console.log('==========================================');
    
    // Launch browser
    browser = await puppeteer.launch({ headless: true });
    const page = await browser.newPage();
    
    // Set viewport
    await page.setViewport({ width: 1280, height: 800 });
    
    // Navigate to login page
    console.log('🔍 Navigating to login page...');
    await page.goto('http://localhost:5173/login', { waitUntil: 'networkidle2' });
    
    // Login as admin
    console.log('🔐 Logging in as admin...');
    await page.type('input[type="email"]', 'pruthvirajpedgaonkar039@gmail.com');
    await page.type('input[type="password"]', 'Pruthviraj@123');
    
    // Submit login form
    await Promise.all([
      page.click('button[type="submit"]'),
      page.waitForNavigation({ waitUntil: 'networkidle2' })
    ]);
    
    // Navigate to IoT Devices section
    console.log('📂 Navigating to IoT Devices section...');
    await page.click('text=IoT Devices');
    await page.waitForTimeout(2000);
    
    // Check for Pi connection features
    console.log('🔍 Checking for Pi connection features...');
    
    // Check for One-Click Raspberry Pi Connection banner
    const hasBanner = await page.$('text=One-Click Raspberry Pi Connection') !== null;
    console.log(hasBanner ? '✅ Found "One-Click Raspberry Pi Connection" banner' : '❌ Missing "One-Click Raspberry Pi Connection" banner');
    
    // Check for PiConnectionManager component
    const hasPiManager = await page.$('text=Raspberry Pi Connection Manager') !== null;
    console.log(hasPiManager ? '✅ Found Pi Connection Manager component' : '❌ Missing Pi Connection Manager component');
    
    // Check for Connect Pi buttons
    const connectButtons = await page.$$('button:has-text("Connect Pi")');
    console.log(connectButtons.length > 0 ? `✅ Found ${connectButtons.length} "Connect Pi" buttons` : '❌ No "Connect Pi" buttons found');
    
    // Check for Connect Pi to New Device button
    const hasConnectNewDevice = await page.$('text=Connect Pi to New Device') !== null;
    console.log(hasConnectNewDevice ? '✅ Found "Connect Pi to New Device" button' : '❌ Missing "Connect Pi to New Device" button');
    
    // Take a screenshot for reference
    await page.screenshot({ path: 'pi_features_check.png', fullPage: true });
    console.log('📸 Screenshot saved as pi_features_check.png');
    
    // Summary
    console.log('\n📋 Summary:');
    console.log('===========');
    if (hasBanner && hasPiManager && connectButtons.length > 0 && hasConnectNewDevice) {
      console.log('🎉 All Pi connection features are visible!');
    } else {
      console.log('⚠️ Some Pi connection features are missing');
      console.log('\n🔧 Troubleshooting tips:');
      console.log('   1. Clear browser cache and hard refresh');
      console.log('   2. Check browser console for JavaScript errors');
      console.log('   3. Verify you are logged in as admin');
      console.log('   4. Check network requests in developer tools');
    }
    
  } catch (error) {
    console.error('❌ Error during checking:', error.message);
  } finally {
    if (browser) {
      await browser.close();
    }
  }
}

// Run the check
checkPiFeatures();