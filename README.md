# Experiments using Reticulum with a Farm Hack Box network

An experiment in linking [Farm Hack Boxes](https://github.com/FarmHack/Farmhackbox-peek)
across a large farm. Some have internet, some have only WiFi, and some have only LoRa
radio. [Reticulum](https://reticulum.network/) joins them into one encrypted network for
files, messages and pages, whether or not the internet is up.

- **[Landing page](https://edgecollective.io/farmhackbox-reticulum/)**: the idea, results and experiments
- **[Transfer planner](https://edgecollective.io/farmhackbox-reticulum/planner.html)**: how long will it take, and how should I send it?
- **[Setup guide](https://edgecollective.io/farmhackbox-reticulum/setup.html)**: computers, radio firmware and a repeater
- **[FARMHACKBOX.md](FARMHACKBOX.md)**: what to install on a Farm Hack Box, and a proposal to show its steward first. **AI agents working on a box: start here.**
- **[INSTALL.md](INSTALL.md)**: a contained install in one folder on any Linux computer, how it interacts with the system, and how to remove it
- **[EXPERIMENTS.md](EXPERIMENTS.md)**: steps, what to record, and what counts as success

```mermaid
flowchart LR
    Net(["Internet<br/>comes and goes"]) -.- House["House box<br/>gateway, library"]
    House <-->|WiFi| Barn["Barn box"]
    House <-->|LoRa| Hill["Hilltop repeater"]
    Hill <-->|LoRa| Field["Field shed box"]
    Hill <-->|LoRa| Farm2["Neighbour's farm"]
    Barn <-.->|WiFi when near| Truck["Truck box<br/>carries big files"]
    Truck <-.->|WiFi when near| Field
```

This is the goal. So far we've tested two computers and one repeater on a desk:

| Test, 2026-12-26 | Link | Result |
|---|---|---|
| Open, then search, a library page | LoRa only | 3.9 s, then 3.7 s |
| Message, each way | LoRa only | 2.9 s and 3.4 s |
| 1 KB, 4 KB and 10 KB files | LoRa only | 8.5 s, 17.9 s and 38.1 s |
| 6 pings through a RAK4631 repeater | LoRa, 2 hops | 6 of 6, usually about 3 s |

We haven't tested range, or anything on a Farm Hack Box itself.

## Tools

| Tool | What it does |
|---|---|
| `scripts/plan_transfer.py FOLDER` | Compresses your real files and estimates the time for each |
| `scripts/serve_library.sh "Barn box"` | Shares `library/` as searchable pages and downloads |
| `scripts/fetch_page.py ADDRESS` | Opens a page from another box and times it |
| `scripts/range_test.py` | Pings a box while you walk, and logs time, hops and signal |
| `scripts/lxmf_test.py` | Sends one message and waits for confirmed delivery |
| `scripts/selftest.sh` | Checks an install without touching the network |

Use Reticulum 1.2.4 on every node. The newest version, 1.6.2, can't talk to it; see
[INSTALL.md](INSTALL.md).

The earlier bench work is in
[reticulum-experiments](https://github.com/edgecollective/reticulum-experiments).
