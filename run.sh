#!/bin/bash
# Run the docx-mcp server

set -e

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the server
python -m docx_mcp.server
