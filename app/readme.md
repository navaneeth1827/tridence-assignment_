# Tredence AI Engineering – Workflow Engine

## Overview

This project implements a minimal workflow/graph engine using Python and FastAPI.

- Nodes are Python "tools" (functions) that read/modify a shared state dict.
- Edges define which node runs after which.
- Supports simple branching based on `state["route"]`.
- Supports looping via edges (with a max step safety limit).
- Includes a sample workflow: **Code Review Mini-Agent**.

## How to Run

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt

uvicorn app.main:app --reload
# or
python -m uvicorn app.main:app --reload
```
