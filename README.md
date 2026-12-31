# Pattudai - AI Round Customizations

Business: Saree manufacturing. The company issues paavu (warp) and cones (weft yarn) to independent weavers, collects sarees weekly, and pays per saree.

All AI-round code is in its own module "Pattudai AI" (apps/pattudai/pattudai/pattudai_ai/). Manual code is untouched.
Only hooks.py and modules.txt were appended to.

---

## 1. Probabilistic Paavu Planner

Why
- The manual forecast gives one date ("paavu ends on 18 Jan"). Real output varies, so a single date is often wrong.
- A loom that runs out of paavu sits idle and the weaver loses income.

Problem it solves
- Tells the manager how likely each loom is to run out, and when to start making the next paavu.
- Respects the limited number of paavus that can be made per day.

What ERPNext lacks
- Production Plan and Master Production Schedule plan from sales demand, not from loom output.
- ERPNext has no idea of looms, paavu or weaver output, and gives no probabilities.

Files (pattudai_ai/)
- planner/config.py - all constants
- planner/history.py - weekly output per loom
- planner/output_model.py - the forecast model
- planner/monte_carlo.py - the simulation
- planner/scheduler.py - the making schedule
- planner/run.py - run_planner(), sync from receipts
- planner/demo_data.py - demo history (seed and clear)
- doctype/weaver_weekly_output, paavu_plan_run, paavu_plan_loom, paavu_plan_task

How it works (3 layers)
- Layer 1, output model
  - Weekly sarees per loom for the last 12 weeks
  - Holt damped-trend smoothing gives next weeks' mean and spread
  - Festival weeks are reduced (Pongal, Deepavali x0.6, Tamil New Year x0.7)
  - New looms with little history are pulled toward the average of their loom type
- Layer 2, Monte Carlo
  - 1,000 simulated futures per running paavu
  - Each week's output is drawn at random from the model and subtracted from the sarees remaining
  - The date the sarees run out is recorded in every simulation
  - Result: P10 (early), P50 (median), P90 (late) dates
  - The random generator is seeded, so a re-run gives the same numbers
- Layer 3, scheduler
  - Need-by date = P20 date (80% sure the loom still has paavu)
  - Latest start = need-by date minus 7 days of paavu-making time
  - If a paavu is already in the central warehouse, it goes to the most urgent loom
  - If a Work Order already exists, the loom is marked covered
  - Otherwise schedule backwards from the latest start, 2 paavus per day, and move earlier if a day is full
- Output is a Paavu Plan Run with one row per loom and one task per paavu to make
- Advisory only: it never creates Work Orders or changes assignments

Calculations
- Holt level = alpha x output + (1 - alpha) x (previous level + damping x previous trend), alpha 0.5, beta 0.2, damping 0.8
- Spread = standard deviation of past forecast errors, with a minimum of 10% of the mean
- Sparse history weight w = weeks / (weeks + 4)
  - Example: 2 weeks averaging 8, loom type average 20: w = 2/6 = 0.33, mean = 0.33 x 8 + 0.67 x 20 = 16
- Exhaustion date from each simulation = the week the running total passes the remaining sarees
- p_idle = share of simulations where the loom runs out before the new paavu is ready
- Risk: High above 50%, Medium 20 to 50%, Low below 20%, Covered if stock or Work Order exists
- Expected idle days = average of max(0, ready date - exhaustion date) over the simulations
- Trend example: a declining loom - plain average says 22 Feb, planner median says 15 Apr

Isolation proof
- Every field of all assignments, Work Orders and Serial Nos is identical before and after a run (hash compared)
- No manual file was edited

Run it
- bench --site pattudai.dev execute pattudai.pattudai_ai.planner.run.run_planner
- Or the "Run Planner" button on the Paavu Plan Run list
- Automatic: every Monday (cron)
- Demo data: planner.demo_data.seed_demo_history / clear_demo_history

Viva line
- "The old forecast gives one date. The planner simulates 1,000 futures, finds when each loom is likely to run out, and schedules paavu making within daily capacity."

---

## 2. Saree Studio - Wholesale Portal (/saree-catalogue)

Why
- Wholesale shops buy in lots, want quantity-based rates, and need to know when stock will be ready.
- Promising stock that is already booked by another shop is the worst mistake.

Problem it solves
- A shop owner sees each design with a promise date based on what is on the looms, and orders in bulk.

What ERPNext lacks
- Standard portal and Webshop show only a stock number and an order status.
- They do not count what is on the looms or what other shops have already booked.

Files
- pattudai_ai/portal/api.py - whitelisted methods (catalogue, availability, request order)
- pattudai_ai/portal/availability.py - the promise date logic
- www/saree-catalogue/index.html, index.py, index.js, index.css - the page
- public/js/vendor/three/ - Three.js (stored locally, works offline)

How it works
- Login required; the customer is found from the Portal User table, so a shop only sees its own data
- Hero: a waving 3D silk cloth (Three.js) with the saree image; falls back to a plain image if WebGL is off
- Order Sheet (main view): thumbnail, design, price slabs, status, bookable quantity, quantity in lots, line total
- Gallery view is available as a toggle
- Totals bar: pieces, designs, value, promised date, minimum order meter, next price break message
- Account strip: credit limit, outstanding, credit available (ERPNext's own credit functions)
- Reorder last order, and "your usual designs"
- Place Order Request creates a DRAFT Sales Order only; the manager confirms
- English / Tamil toggle

Calculations
- Available to Promise (ATP) = stock + remaining sarees on running paavus - open order quantity
  - Open order quantity = Sales Order qty - delivered qty, for draft and submitted orders
- Status and promise date
  - Quantity <= stock: Available now, today + 2 days dispatch
  - Else if quantity <= ATP: In production, today + ceil(extra / weekly output x 7) days + 2 days finishing
  - Else: Made to order, today + 21 days
  - Example: extra 60 sarees, looms weave 20 a week: ceil(60 / 20 x 7) = 21 days + 2 = 23 days
- Price slabs are read from standard Pricing Rules (for example 6+: 850, 24+: 800); no new pricing engine
- Lot size = the item's minimum order quantity (default 6)
- Over-credit orders get a warning and a remark on the Sales Order

Viva line
- "Standard stock says what is in the warehouse. I count what is on the looms and subtract what other shops have booked, so I never promise the same saree twice."

---

## 3. Paavu Lifecycle Automation (Paavu Delivery + Paavu Issue)

Why
- Giving a paavu to a weaver takes about 5 screens and 5 manual links.
- When a replacement paavu is made, nothing tells anyone to move it.

Problem it solves
- One voucher gives a paavu to a weaver.
- A finished replacement paavu is prepared for delivery automatically, as drafts.

What ERPNext lacks
- Manufacturing, stock transfer, purchase order and subcontracting are separate operations with no link between them.
- Nothing links a manufactured paavu to the weaver and loom that is waiting for it.

Files (pattudai_ai/)
- lifecycle/delivery.py, issue.py, transfer.py
- doctype/paavu_delivery/ (log), doctype/paavu_issue/ (voucher)
- public/js/pattudai_ai/give_paavu.js (button on Weaver Profile), paavu_issue.js (form)
- hooks.py: Stock Entry on_submit and the Weaver Profile script

Part 1 - Paavu Delivery (automatic, drafts only)
- Trigger: a Manufacture entry for a Work Order made by the replacement job
- Finds the weaver and his warehouse from the Work Order's assignment
- Creates a DRAFT Material Transfer with the manufactured serial number attached
- Creates a ToDo and a Notification for the stock and production managers
- Idempotent: one Paavu Delivery per Work Order, running twice creates nothing new
- If no assignment is linked: marked "Needs attention", and the submit is never blocked

Part 2 - Paavu Issue (one voucher, one submit)
- User picks the weaver, a free loom, the paavu item (filtered to the loom type) and the serial
- A "What will be posted" summary shows before submit
- On submit, in one transaction:
  - Paavu Material Transfer to the weaver warehouse (skipped if already there)
  - Subcontracted Purchase Order
  - Subcontracting Order (ERPNext's own mapper)
  - Cone issue "Send to Subcontractor" entry (ERPNext's own function)
  - Paavu Loom Assignment (all the manual validations still run)
- Any error rolls everything back; nothing is half-done
- Cancel reverses in the opposite order and is blocked if the assignment already has production or a receipt

Calculations
- Expected sarees = the paavu item's capacity (for example 160)
- Wage rate defaults from the last order for this weaver and saree item
- Order value = expected sarees x wage rate (160 x Rs 100 = Rs 16,000)
- Cones issued = expected sarees / 7 from the BOM (160 / 7 = 22.857)
- Rollback proof: Stock Ledger Entries 98 -> 102 during the failed submit -> back to 98

Isolation
- No manual or earlier AI file edited; only hooks.py was appended to
- Standard documents are created only through ERPNext's own functions

Viva line
- "ERPNext needs five screens to give a paavu to a weaver. I orchestrate its own documents in one transaction, so a mistake rolls everything back, and anything automatic is only a draft."

---

## 4. Yarn Leakage Detector

Why
- ERPNext deducts yarn at the standard rate when sarees are received (one cone per seven sarees here).
- Waste, hoarding and loss never show up as numbers.

Problem it solves
- Shows which weavers are drifting away from normal yarn use, and the rupee value at stake.

What ERPNext lacks
- Subcontracted Raw Materials To Be Transferred, Stock Balance and Stock Ledger show quantities but do not compare issue against standard use per weaver over time, or flag drift.

Files (pattudai_ai/)
- yarn/config.py - thresholds
- yarn/ledger.py - weekly sync from stock records
- yarn/analysis.py - median, MAD, CUSUM, shrinkage, value at risk
- yarn/demo_data.py - demo history
- yarn/run.py - run_check(), notifications
- doctype/weaver_yarn_weekly, yarn_variance_run, yarn_variance_weaver

How it works
- Each week, per weaver and yarn: issued, standard consumption, balance, stock adjustments
- Peer check: compare a weaver with the other weavers for the same yarn
- Drift check: compare a weaver with his own first four weeks (CUSUM)
- Flags: Normal (green), Watch (orange), Investigate (red), each with a one-line reason
- Investigate weavers create an in-app Notification for the Production Manager and Managing Director
- Read-only: no stock record, order or assignment is changed
- Runs every Monday 6 AM, or from the Run Check button

Calculations
- Issue ratio = issued / standard (1.0 is perfect, 3% waste is allowed)
- Cover weeks = balance / weekly standard use (1 week buffer allowed)
- Shrinkage = negative stock adjustments / issued
- Robust peer z = 0.6745 x (ratio - peer median) / MAD, with MAD at least 0.02
  - Example: ratio 1.21, median 1.03: 0.6745 x 0.18 / 0.02 = 6.07
- CUSUM = max(0, previous + (ratio - baseline) - k), k = 0.01, alarm above h = 0.08
  - Example: 0.03 + 1.11 - 1.03 - 0.01 = 0.10, above 0.08 so alarm
- Value at risk = max(0, issued - standard x 1.03 - 1 week standard) x rate
  - Example: 96.8 - 82.4 - 10 = 4.4 cones x Rs 500 = Rs 2,200
- Investigate if z >= 2.5, or CUSUM alarm, or shrinkage > 5%; Watch if z >= 1.5 or cover > 3 weeks

Notes
- Rows with no standard consumption show an unconsumed issue and need a physical check
- Most data in the demo is labelled demo; clear it with yarn.demo_data.clear_demo_history

Viva line
- "ERPNext consumes yarn by formula, so waste is invisible. I compare what each weaver was issued against what his sarees should have used, check him against his peers and his own history, and show the rupee value."

---

## 5. Tamil Weaver Receipt (print format + auto PDF)

Why
- Weavers are paid per saree and need a clear slip in Tamil, showing what was received and what remains on each paavu.

Problem it solves
- One printed slip per weaver per week, generated automatically.

What ERPNext lacks
- A standard print format can only print fields of the receipt.
- The loom progress (sarees so far, capacity, balance) lives in our own doctype.

Files
- pattudai_ai/weaver_slip/helpers.py - gets progress for a receipt row and the weekly rows
- pattudai_ai/weaver_slip/attach_pdf.py - on-submit PDF job
- pattudai_ai/print_format/weaver_receipt_tamil/ - the Tamil print format
- public/js/pattudai_ai/weaver_slip.js - "Print Weaver Slip" button
- hooks.py - jinja helper, on_submit job, button script

How it works
- Print format "Weaver Receipt Tamil" shows only rows linked to a loom assignment
- Columns: loom and paavu, saree type, this week, rejected, progress bar, wage rate, amount
- Weekly slip: all receipts of the same weaver and posting date print together as one slip
- On submit, a background job renders the PDF and attaches it privately to the receipts
  - Waits until no draft receipt remains for that weaver and date
  - A failure never blocks the submit
- Uses an installed Tamil font; no internet fonts, so it works offline

Calculations
- Amount = accepted quantity x wage rate (the service charge, not the stock value)
- Total sarees = accepted quantity only; rejected sarees have their own column
- Progress = produced so far / capacity, remaining = capacity - produced

Viva line
- "The slip pulls live loom progress from my own doctype through a Jinja helper, and the PDF is attached automatically after the weekly collection."

---

## 6. Weaver Performance Report

Why
- The owner needs to compare weavers on output, quality and loom use.

What ERPNext lacks
- Supplier Scorecard and the subcontract reports do not know looms, paavu or the 120-saree target.

Files
- report/weaver_performance/ (weaver_performance.py, .js, .json)

How it works
- Filters: company, from date, to date, weaver, loom type
- One row per weaver, summary cards, and a bar chart (a weekly line chart when one weaver is chosen)
- Row click opens the Weaver Profile; red colouring for weak values

Calculations
- Loom utilization = looms with a running paavu / active looms (red below 70%)
- Rejection % = rejected / (accepted + rejected) (red above 5%)
- Average weekly output per loom = sarees received / weeks / active looms
- Shortfall vs target = sum of max(0, 120 - produced) for completed or closed paavus
- On-target % = completed paavus with at least 120 sarees / completed paavus (red below 80%)

---

## How the pieces connect
- Weekly collection makes draft receipts per loom, linked to the paavu assignment
- Submitting a receipt updates production, and the planner and yarn detector use that data
- The portal uses running assignments to promise dates
- The slip prints the same receipts

## Setup
- bench --site pattudai.dev migrate
- bench build --app pattudai
- bench restart
- bench --site pattudai.dev export-fixtures
- Roles: Pattudai Production Manager, Managing Director (create if missing)
- Needs the bench scheduler and workers running for automatic jobs

## Demo data
- Planner and yarn detector include labelled demo history; clear it with the clear_demo_history functions
