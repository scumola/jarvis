#!/bin/bash
#
# Convenience script to run overnight learning session
#
# This will run Jarvis in learning mode for 8 hours with 45-second delays
# Perfect for running overnight while you sleep!
#
# Usage:
#   ./run_overnight_learning.sh          # Default: 8 hours
#   ./run_overnight_learning.sh 4h       # Custom: 4 hours
#   ./run_overnight_learning.sh 100      # Custom: 100 sessions

set -e

# Change to script directory
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Default duration
DURATION="${1:-8h}"

# Log file with timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="logs/overnight_learning_${TIMESTAMP}.log"

echo "🌙 Starting Overnight Learning Session"
echo "Duration: $DURATION"
echo "Log file: $LOG_FILE"
echo ""
echo "💡 Tip: Run in screen/tmux if SSH'ing"
echo "   screen -S jarvis_learning"
echo "   ./run_overnight_learning.sh"
echo "   Ctrl+A D to detach"
echo ""
echo "Press Enter to start, Ctrl+C to cancel..."
read

# Check if duration is a number (sessions) or ends with h/m (time)
if [[ "$DURATION" =~ ^[0-9]+$ ]]; then
    # It's a session count
    python3 scripts/overnight_learning.py --sessions "$DURATION" --delay 45 2>&1 | tee "$LOG_FILE"
else
    # It's a duration
    python3 scripts/overnight_learning.py --duration "$DURATION" --delay 45 2>&1 | tee "$LOG_FILE"
fi

echo ""
echo "✅ Learning session complete!"
echo "📊 Check logs at: $LOG_FILE"
echo ""
echo "To review what was learned:"
echo "  grep '✅ VERIFIED' $LOG_FILE | wc -l    # Success count"
echo "  grep '❌ NOT VERIFIED' $LOG_FILE | wc -l  # Failure count"
