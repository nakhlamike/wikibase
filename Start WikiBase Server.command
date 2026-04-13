#!/bin/bash
# Double-click this to start WikiBase server + remote tunnel.
# Your iPhone connects automatically.

cd "$(dirname "$0")"

echo ""
echo "  ┌─────────────────────────────────┐"
echo "  │     WikiBase Server Starting     │"
echo "  └─────────────────────────────────┘"
echo ""

# Start wiki server in background
python3 tools/server.py --port 8888 &
SERVER_PID=$!
sleep 2

# Get local IP
LOCAL_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo "localhost")
echo "  Local:  http://$LOCAL_IP:8888"

# Start cloudflare tunnel
echo "  Starting tunnel for remote access..."
cloudflared tunnel --url http://localhost:8888 2>&1 | while read line; do
    URL=$(echo "$line" | grep -o 'https://[^ ]*trycloudflare.com')
    if [ -n "$URL" ]; then
        echo ""
        echo "  ┌─────────────────────────────────────────────┐"
        echo "  │  REMOTE URL (use this in iPhone Settings):  │"
        echo "  │  $URL  │"
        echo "  └─────────────────────────────────────────────┘"
        echo ""
        echo "  Server is running. Close this window to stop."
        echo ""
        # Save URL for reference
        echo "$URL" > /tmp/wikibase-tunnel-url.txt
    fi
done &
TUNNEL_PID=$!

# Wait for Ctrl+C
trap "kill $SERVER_PID $TUNNEL_PID 2>/dev/null; echo 'Stopped.'; exit" INT TERM
wait
