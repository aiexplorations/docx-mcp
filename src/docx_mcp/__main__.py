# Copyright (c) 2024 Rajesh
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""
Entry point for running docx-mcp as an MCP server.

This module is invoked when running: python -m docx_mcp
It starts the MCP server on stdio transport for Claude Desktop integration.
"""

import logging
import os
import sys
import warnings

from docx_mcp.server import app

# Suppress ALL warnings to keep output clean
warnings.filterwarnings("ignore")
os.environ["PYTHONWARNINGS"] = "ignore"

# Configure logging ONLY for errors (to stderr only)
logging.basicConfig(
    level=logging.ERROR,  # Only ERROR level, suppress everything else
    format='%(levelname)s: %(message)s',
    stream=sys.stderr,
    force=True
)

# Silence specific noisy loggers
logging.getLogger("asyncio").setLevel(logging.CRITICAL)
logging.getLogger("pydantic").setLevel(logging.CRITICAL)
logging.getLogger("docx_mcp").setLevel(logging.CRITICAL)
logging.getLogger("mcp").setLevel(logging.CRITICAL)
logging.getLogger("mcp.server").setLevel(logging.CRITICAL)
logging.getLogger("mcp.server.lowlevel").setLevel(logging.CRITICAL)

if __name__ == "__main__":
    try:
        app.run(transport="stdio")
    except KeyboardInterrupt:
        pass
    except Exception as e:
        sys.stderr.write(f"Error: {e}\n")
        sys.exit(1)
