# Set up tailscale connection
if [ ! -z $TAILSCALE_KEY ]; then tailscale up --accept-routes --authkey $TAILSCALE_KEY; fi
