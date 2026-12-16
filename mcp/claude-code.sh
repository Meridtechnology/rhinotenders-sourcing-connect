#!/usr/bin/env bash
# Register RhinoTenders Sourcing MCP in Claude Code
# Export RHINO_CONNECT_KEY in your shell before running.

claude mcp add --transport http rhinotenders-sourcing \
  https://mcp.rhinotenders.com/sourcing \
  --header "Authorization: Bearer ${RHINO_CONNECT_KEY}"
