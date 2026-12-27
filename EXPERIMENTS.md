# Experiments

Each asks one question and says what would count as success. Record the date, place,
weather, distances, radio settings and versions every time. Unless noted, settings are
915 MHz, 125 kHz, SF8, CR5, 7 dBm.

| # | Experiment | Status |
|---|---|---|
| 1 | How far does it reach? | Next. Repeater works on the desk |
| 2 | Pull the plug | Ready to try |
| 3 | The card catalogue | Pages and search work over LoRa on the desk |
| 4 | Check the planner | 106 bytes to 10 KB done, direct only |
| 5 | The truck run | Needs a second box with WiFi |
| 6 | Field phone | Needs a phone app |
| 7 | Ask the gateway | Needs a small program |
| 8 | Blackout day | After the others |

What each experiment needs installed is in [FARMHACKBOX.md](FARMHACKBOX.md#what-each-experiment-needs).

## 1. How far does it reach?

**Question:** where does the direct link stop, and does a repeater bring it back?

Follow the [field test steps](https://edgecollective.io/farmhackbox-reticulum/setup.html#field),
using `scripts/range_test.py`. Repeat at places that matter: far gate, pump house, low
ground, inside a metal shed.

**Success:** pings fail with the repeater off and return at 2 hops with it on, in the
same spot. **Keep:** the CSV, and a farm map marked with good, weak and dead spots.

## 2. Pull the plug

**Question:** does anything on the farm depend on the internet without us knowing?

1. Connect two boxes over WiFi and start sending a file that takes a few minutes.
2. Unplug the router's *internet* cable, leaving WiFi on.
3. Then send a message and open a library page.
4. Repeat with the router off completely and LoRa enabled.

**Success:** step 3 works normally, and step 4 works more slowly. Note whether a
transfer already under way survives the switch to LoRa. It may need restarting.

## 3. The card catalogue

**Question:** is searching a library by radio pleasant enough to use?

1. On the house box, put real files in `library/files` and run `scripts/serve_library.sh "House box"`.
2. From the field, open the page with NomadNet or `scripts/fetch_page.py`.
3. Search, pick a file under 50 KB, and fetch it.
4. Ask someone who hasn't seen it before to do the same.

**Success:** they find and receive a useful file without help. **Keep:** page and search
times, estimated against actual download time, and what confused them.

## 4. Check the planner

**Question:** can we trust the estimates?

Send files of 25, 70 and 200 KB with `rncp`, three times each, direct and then through
the repeater. Try SF7 and SF10, changing every radio to match.

**Success:** estimates are within 20%. If not, correct the constants in
`scripts/plan_transfer.py`, `planner.html` and `library/pages/index.mu` together.

## 5. The truck run

**Question:** at what size does driving beat radio?

1. From the field, send a message asking for a file.
2. The truck box collects it over WiFi in the yard, then drives out.
3. It hands the file over by WiFi.
4. Send the same file by LoRa and compare.

**Success:** a break-even size for this farm, such as "over 1 MB, wait for the truck".
**Try next:** let the truck box hold messages for boxes that are out of reach, using an
LXMF propagation node.

## 6. Field phone

**Question:** can someone in the field message the house with an ordinary phone?

Connect a phone to the nearest box's WiFi and send a message to a box reachable only by
LoRa. The box in between needs `enable_transport = Yes`. Check the app's Reticulum
version first: see the [setup guide](https://edgecollective.io/farmhackbox-reticulum/setup.html#phone).

**Success:** a message and its reply arrive, and the phone shows them as delivered.

## 7. Ask the gateway

**Question:** can one connection serve the whole farm, politely?

Write a small program for the house box that accepts requests from a list of known
senders, such as `forecast` or `get compost guide`. It fetches the answer when online
and sends back plain text, with an estimate first if it is large.

**Success:** a field box with no internet gets a forecast in under a minute, and a
request made during an outage is answered when the connection returns.

## 8. Blackout day

**Question:** what does a working day need from the internet?

Turn it off from breakfast to dinner. Use boxes, radio and paper. Keep a phone
available for emergencies.

**Success:** an honest list of what worked, what broke and what people missed.

## More to build

- **Three sizes of everything:** title, summary and full file for each document.
- **Send only what changed:** compare file fingerprints, then send differences.
- **The night shift:** a queue that sends smallest first and pauses for messages.
- **Wish lists:** boxes post what they want, and anyone passing can bring it.
- **Notes that come home:** short field forms that become searchable records.
- **Farm notices:** frost, gates and pumps, one message each.
