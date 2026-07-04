# Multi-Agent Fanout Protocol

This repo contains a small prototype for MAFP, a protocol for agent fanout, delegation, and communication control.

It includes:

- Python protocol engine
- local web UI
- research simulator
- MATLAB numerical simulation
- paper draft
- patent notes

Run the UI:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m polycall_agent_protocol.ui_server --host 127.0.0.1 --port 8765
```

Then open:

```text
http://127.0.0.1:8765
```

Run tests:

```bash
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest
```
