# gstack-pipeline-demo

Companion demo repository for the **AIGeeks** YouTube tutorial on [`garrytan/gstack`](https://github.com/garrytan/gstack) (MIT license, v1.115.0.0).

This lightweight, zero-dependency Python demo lets you inspect and run the core **gstack** workflow (`/office-hours` -> `/plan-ceo-review` / `/plan-eng-review` -> `/review` -> `/gstack-ship`), plus the destructive-command guard (`/careful`) and `/freeze` directory lock, on a 100% synthetic SaaS billing app (**PulseBilling**).

## What's Inside

- `app/orders.py` — Synthetic order pagination module showing the exact off-by-one bug (`page * PAGE_SIZE`) and missing `?page=abc` validation caught by `/review` even when naive tests pass.
- `app/guard_sim.py` — Interactive vs headless (`claude -p`) destructive-command guard simulator and `/freeze` directory boundary check.
- `dashboard_server.py` — Light-mode browser dashboard (`http://127.0.0.1:8766`) with live pagination bug/fix toggle, PR evidence viewer, guard simulator, and the 3 verified production traps from gstack's public evals.
- `verify_demo.py` — Automated 8-check verification suite.

## Quick Start

```bash
# 1. Run all 8 automated checks
python3 verify_demo.py

# 2. Launch the interactive light-mode browser dashboard
python3 dashboard_server.py
# Open http://127.0.0.1:8766
```

## Official Upstream Repo

- **gstack:** https://github.com/garrytan/gstack
- **Public Evals:** https://github.com/garrytan/gstack-evals

All data in this repository is 100% synthetic. No API keys or external services are required. MIT License.
