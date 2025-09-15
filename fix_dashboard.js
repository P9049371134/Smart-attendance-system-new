// Script to fix the ComprehensiveAdminDashboard.jsx file
const fs = require('fs');

// Read the file
let content = fs.readFileSync('/Users/pruthviraj/smart-attendance/frontend/src/pages/ComprehensiveAdminDashboard.jsx', 'utf8');

// Remove the invalid code block
content = content.replace(
  /\s*import React from 'react'\s*\n\s*function App\(\) \{[\s\S]*?^\s*\}\s*\n\s*\)/m,
  ''
);

// Write the fixed content back to the file
fs.writeFileSync('/Users/pruthviraj/smart-attendance/frontend/src/pages/ComprehensiveAdminDashboard.jsx', content);

console.log('Fixed the ComprehensiveAdminDashboard.jsx file');