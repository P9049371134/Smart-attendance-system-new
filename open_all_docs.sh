#!/bin/bash

# Open All Documentation
# Opens all important documentation files

echo "📚 Opening All Important Documentation..."
echo "========================================"

# Array of documentation files to open
docs=(
    "YOUR_LAUNCH_INSTRUCTIONS.md"
    "FINAL_LAUNCH_GUIDE.md"
    "FULL_SOLUTION_SUMMARY.md"
    "AUTOMATION_GUIDE.md"
)

# Check OS and open documentation files
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    for doc in "${docs[@]}"; do
        if [ -f "$doc" ]; then
            echo "Opening $doc..."
            open "$doc"
            sleep 1
        fi
    done
    open https://dashboard.render.com
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    for doc in "${docs[@]}"; do
        if [ -f "$doc" ]; then
            echo "Opening $doc..."
            xdg-open "$doc"
            sleep 1
        fi
    done
    xdg-open https://dashboard.render.com
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows
    for doc in "${docs[@]}"; do
        if [ -f "$doc" ]; then
            echo "Opening $doc..."
            start "$doc"
            sleep 1
        fi
    done
    start https://dashboard.render.com
else
    echo "Please open these files manually:"
    for doc in "${docs[@]}"; do
        if [ -f "$doc" ]; then
            echo "  - $doc"
        fi
    done
    echo "And visit https://dashboard.render.com in your browser"
fi

echo ""
echo "✅ All documentation opened!"
echo "✅ Render.com dashboard opened!"
echo ""
echo "📋 Next steps:"
echo "1. Read the documentation"
echo "2. Run: ./start_deployment.sh"
echo "3. Follow the interactive guide"
echo ""
echo "Your Smart Attendance System will be live in 10 minutes! 🚀"