#!/bin/bash

# Open Launch Guide
# Opens the most important documentation for deployment

echo "🚀 Opening Your Launch Instructions..."
echo "====================================="

# Check OS and open the main launch guide
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open YOUR_LAUNCH_INSTRUCTIONS.md
    open https://dashboard.render.com
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    xdg-open YOUR_LAUNCH_INSTRUCTIONS.md
    xdg-open https://dashboard.render.com
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows
    start YOUR_LAUNCH_INSTRUCTIONS.md
    start https://dashboard.render.com
else
    echo "Please open YOUR_LAUNCH_INSTRUCTIONS.md in your text editor"
    echo "And visit https://dashboard.render.com in your browser"
fi

echo "✅ Launch guide opened!"
echo "✅ Render.com dashboard opened!"
echo ""
echo "📋 Next steps:"
echo "1. Read YOUR_LAUNCH_INSTRUCTIONS.md"
echo "2. Run: ./start_deployment.sh"
echo "3. Follow the interactive guide"
echo ""
echo "Your Smart Attendance System will be live in 10 minutes! 🚀"