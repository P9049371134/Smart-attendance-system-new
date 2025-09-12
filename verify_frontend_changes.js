// Simple script to verify frontend changes
const fs = require('fs');
const path = require('path');

console.log('🔍 Verifying frontend changes...');

// Check if the AdminDashboard has the new tab
const adminDashboardPath = path.join(__dirname, 'frontend', 'src', 'pages', 'AdminDashboard.jsx');
if (fs.existsSync(adminDashboardPath)) {
  const adminDashboardContent = fs.readFileSync(adminDashboardPath, 'utf8');
  
  if (adminDashboardContent.includes('Raspberry Pi Connection Features')) {
    console.log('✅ Raspberry Pi Connection Features tab found in AdminDashboard');
  } else {
    console.log('❌ Raspberry Pi Connection Features tab NOT found in AdminDashboard');
  }
  
  if (adminDashboardContent.includes('pi-connection')) {
    console.log('✅ Pi connection tab routing found in AdminDashboard');
  } else {
    console.log('❌ Pi connection tab routing NOT found in AdminDashboard');
  }
} else {
  console.log('❌ AdminDashboard.jsx file not found');
}

// Check if PiConnectionManager has been updated
const piConnectionManagerPath = path.join(__dirname, 'frontend', 'src', 'components', 'PiConnectionManager.jsx');
if (fs.existsSync(piConnectionManagerPath)) {
  const piConnectionManagerContent = fs.readFileSync(piConnectionManagerPath, 'utf8');
  
  if (piConnectionManagerContent.includes('Raspberry Pi Connection Features')) {
    console.log('✅ PiConnectionManager title updated correctly');
  } else {
    console.log('❌ PiConnectionManager title NOT updated correctly');
  }
} else {
  console.log('❌ PiConnectionManager.jsx file not found');
}

console.log('\n📝 Next steps:');
console.log('1. Open your browser and go to: http://localhost:5173');
console.log('2. Log in as admin with:');
console.log('   Email: pruthvirajpedgaonkar039@gmail.com');
console.log('   Password: Pruthviraj@123');
console.log('3. Look for the "Raspberry Pi Connection Features" tab in the navigation');
console.log('4. Click on it to see the Pi connection interface');