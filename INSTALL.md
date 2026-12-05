# Native local installation

Supported target: x86-64 Windows and Ubuntu, CPython 3.11 or 3.12. No Node, GPU, Blender, Java or sibling service is required. Install Python and, on Ubuntu, the matching python3-venv package yourself if absent.

Windows PowerShell:

    powershell -ExecutionPolicy Bypass -File .\install.ps1
    .\aethergraph.ps1 doctor
    .\aethergraph.ps1 serve --workspace "graph projects"

Ubuntu:

    bash install.sh
    bash aethergraph.sh doctor
    bash aethergraph.sh serve --workspace "graph projects"

Open http://127.0.0.1:8774. Use --port for conflicts. Ctrl+C shuts down the local server. Paths are relative to the invocation directory for launchers. The installer uses a repository-local virtual environment.

## Offline wheelhouse

On a connected machine with the same OS, architecture and Python minor version:

    python scripts/wheelhouse.py prepare /path/to/wheelhouse

Transfer the whole directory and this source checkout. Verify the SHA-256 manifest via an independently trusted transfer channel (the manifest checks integrity, not publisher identity).

Ubuntu: `bash install.sh --wheelhouse /path/to/wheelhouse`.
Windows: `powershell -ExecutionPolicy Bypass -File .\install.ps1 -Wheelhouse C:\path\to\wheelhouse`.

Installation uses --no-index and a verified local wheelhouse. To rebuild after a lock change, prepare a new directory; do not silently reuse old wheelhouse content. No automatic system package installation. FFmpeg and ffprobe on PATH are optional; without them SVG/PNG and frame export still work.

## Recovery

Stop the server before copying an entire workspace; retain graph, source, run and manifest files. Restore to a new directory and run `aethergraph validate restored-project` before use. Never delete a project to repair an interrupted job. Interrupted installs can be retried after moving the incomplete .venv aside. Unsupported schemas fail closed. The RSS watchdog is sampled and is not an OS-level hard memory sandbox.
