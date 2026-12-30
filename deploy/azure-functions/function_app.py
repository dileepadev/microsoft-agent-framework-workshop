"""
OpsAgent on Azure Functions.

The API is an ASGI app, and Functions can serve one as it is. This file is all
the host needs. `python deploy/build.py azure-functions` puts the agent beside it.
"""

import tempfile
from pathlib import Path

import azure.functions as func

from api import create_app

# The deployed package can be read-only, so conversations go to the temporary
# folder. They last as long as the instance does.
api = create_app(storage_dir=Path(tempfile.gettempdir()) / "opsagent-sessions")

# Anonymous means anyone with the address can call it. FUNCTION asks for a key,
# but a browser client could not keep that key secret.
app = func.AsgiFunctionApp(app=api, http_auth_level=func.AuthLevel.ANONYMOUS)
