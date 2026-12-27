# What to install on a Farm Hack Box

For an AI agent, or a person, preparing a Farm Hack Box for the
[experiments](EXPERIMENTS.md). Read this, run the read-only checks, then show the
box's steward the proposal below. **Install nothing until they agree.**

## In short

- **Install:** three Python packages, in one new folder in a home folder:
  `rns` 1.2.4 (Reticulum), `lxmf` 0.9.7 (messages) and `nomadnet` 1.0.3 (pages).
- **Don't change:** anything in `/srv/farmhack`, the box's web server, its apps or its
  farm records. None of the experiments needs that.
- **Doesn't need:** `sudo` (except possibly for USB radio access, a missing
  `python3-venv` or a firewall rule), a background service, or an account.
- **Needs internet once,** to download. After that it works offline.
- **Undo:** stop it and delete the folder.

**Status:** the install and self-test passed on a Raspberry Pi 5 with Debian 13, the same computer as a Tier 1
farm box, but not yet on a real Farm Hack Box. Tell the steward that.

## Which boxes

| Farm Hack Box size | What to do |
|---|---|
| Tier 1, farm box (Raspberry Pi 5) | Follow this page |
| Tier 2, aggregator (laptop) and Tier 3, regional anchor (desktop) | Same steps if it runs Linux. Tested on one Linux laptop, not on these machines |
| Tier 0, phone | Nothing here. Use a messaging app: see the [setup guide](https://edgecollective.io/farmhackbox-reticulum/setup.html#phone) |
| Tier 0, Pi Zero | Not tested |

Every experiment needs at least two nodes. A Linux laptop can stand in for the second box.

## What each experiment needs

"Base" is the software above, on every box taking part.

| Experiment | Needs |
|---|---|
| 1. How far does it reach? | Base, a LoRa radio on both nodes, one repeater |
| 2. Pull the plug | Base, both boxes on the same WiFi or Ethernet. LoRa radios for its last step |
| 3. The card catalogue | Base, and files the steward chooses to share. LoRa radios to try it by radio |
| 4. Check the planner | Base, LoRa radios, one repeater |
| 5. The truck run | Base on three boxes, LoRa radios on two |
| 6. Field phone | Base on two boxes, LoRa radios on both, a phone app |
| 7. Ask the gateway | Base, plus a program that isn't written yet. **Don't propose this one yet** |
| 8. Blackout day | Whatever the earlier experiments used |

Suggest starting with 2 or 3 over WiFi. They need no extra hardware.

**LoRa radio:** a board supported by [RNode firmware](https://github.com/markqvist/RNode_Firmware),
connected by USB, with an antenna for the local band. We used a Heltec LoRa32 v3 and v4.
**Repeater:** we used a RAK4631 with a USB battery. Flashing is in the
[setup guide](https://edgecollective.io/farmhackbox-reticulum/setup.html#firmware).

## 1. Check the box

These commands only read. Run them as the user who will run the experiment, not root.

```sh
id -un; uname -m; . /etc/os-release; echo "$PRETTY_NAME"
python3 --version                                   # tested with 3.12 and 3.13
python3 -c 'import ensurepip, venv; print("venv ok")'
command -v git
df -h "$HOME" | tail -1; free -h | grep Mem
ls -d ~/farmhackbox-reticulum ~/.reticulum /etc/reticulum ~/.config/reticulum 2>/dev/null
pgrep -a rnsd
ss -ltn | grep ':4343 '
ls -l /dev/serial/by-id/ 2>/dev/null; id -nG
```

| If you find | Then |
|---|---|
| No `venv ok` | Ask to run `sudo apt install python3-venv` |
| `~/farmhackbox-reticulum` exists | Stop and ask. Don't overwrite it |
| Reticulum already there or running | Leave it alone. This install keeps apart from it. Tell the steward, since only one program can use a radio at a time |
| Port 4343 in use | Choose another port, and use it on both boxes |
| A radio is connected, but `dialout` isn't in the groups | Ask to run `sudo usermod -aG dialout $USER`, then log in again |

## 2. Propose it

Fill in the brackets from the checks, and remove lines that don't apply.

> **Proposal: try Reticulum on this Farm Hack Box**
>
> **Why:** to test [experiment name]: [its question from EXPERIMENTS.md].
>
> **What I'd install:** three Python packages in a new folder,
> `~/farmhackbox-reticulum`. About 60 MB; this box has [free space] free.
>
> **What stays the same:** the box's apps, website and farm records. Nothing starts at
> boot.
>
> **While it runs:** it uses about 40 MB of memory, or 95 MB when sharing
> a library. It opens port 4343 to other
> devices on this network.
> [If using a radio: it transmits on [frequency] at low power.]
> [If sharing a library: anyone who can reach it can read these files: [list].]
>
> **What I checked:** [results that matter, such as Reticulum already present].
>
> **Not certain:** the install has been tested on a Raspberry Pi 5, but not on a real Farm
> Hack Box.
>
> **To undo it:** I stop it and delete that folder. Its addresses are lost for good.
>
> **May I:**
> 1. Install it and run a self-test that stays inside this box?
> 2. Then open port 4343 on this network and connect to [other box]?
> 3. [Use the radio on [port]? Is its antenna attached, and is [frequency] legal here?]

Treat each question separately. A yes to 1 isn't a yes to 2 or 3. Ask again before
flashing a radio, using `sudo`, changing a firewall, starting anything at boot, or
joining a public Reticulum network.

## 3. Install and test, after a yes to 1

```sh
cd ~ && git clone https://github.com/edgecollective/farmhackbox-reticulum.git
cd ~/farmhackbox-reticulum
python3 -m venv .venv
.venv/bin/pip install rns==1.2.4 lxmf==0.9.7 nomadnet==1.0.3
scripts/selftest.sh
```

It should end with `PASS: rnsd 1.2.4 sent and received a file`. If it doesn't, stop and
show the steward the output. Don't upgrade to fix it: Reticulum 1.6.2 can't talk to 1.2.4.

## 4. Connect two boxes, after a yes to 2

Create the settings on both boxes with [step 4 of INSTALL.md](INSTALL.md#4-configure).
Give one the `TCP Server` link and the other the `TCP Client` link, with the first
box's local address. For radio, add the `LoRa RNode` link to both. Then, on both:

```sh
cd ~/farmhackbox-reticulum
.venv/bin/rnsd --config "$PWD/rnsconfig"            # leave open; Ctrl-C stops it
```

In a second terminal, every link should say `Status: Up`:

```sh
cd ~/farmhackbox-reticulum
.venv/bin/rnstatus --config "$PWD/rnsconfig"
```

Send `payloads/hello.txt` as in [step 5 of INSTALL.md](INSTALL.md#5-run), and compare
`sha256sum` on both boxes. Then follow the chosen experiment. Two differences on a box
installed this way:

- Run scripts as `.venv/bin/python scripts/NAME.py --config "$PWD/rnsconfig" ...`.
  `lxmf_test.py` has no `--config` option, so use NomadNet for messages.
- For LoRa-only tests, set `enabled = No` on the TCP link in `rnsconfig/config` and
  restart `rnsd`.

**Sharing a library:** copy only the files the steward names into `library/files`. Don't
link or copy all of `/srv/farmhack`: it may hold private farm records, and anyone who
can reach the node can read what's shared.

## 5. Report back

Tell the steward what was installed and where, whether the self-test passed, what is
running now, how to stop it, and the results. Record results as EXPERIMENTS.md asks,
without private addresses, keys or farm records.

## 6. Remove it

Stop everything started from the folder, offer to save `received/` and any
`range-*.csv`, then with the steward's agreement:

```sh
rm -r ~/farmhackbox-reticulum
```

[INSTALL.md](INSTALL.md#uninstall) covers anything done with `sudo` or to a radio.
