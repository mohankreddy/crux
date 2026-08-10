# Crux

## A process language and runtime for agentic business operations

Version 0.1, July 2026

---

## Contents

**Part I. Foundations**
1. What Crux is
2. Why a new language
3. Three objects that are not the same thing
4. The crux
5. A first program
6. From a sentence to a running automation

**Part II. The type system**
7. Fact, belief, and prediction
8. Base types
9. Expressions and the standard library
10. Selectors and collections

**Part III. The effect system**
11. The effect record
12. Reversibility
13. Composition and backward propagation
14. The commit frontier, formally
15. Radius, and why fan-out must be bounded
16. Taint
17. Authority as a requirement
18. Cost

**Part IV. Language reference**
19. Program structure
20. Operation declarations
21. Process headers
22. Blocks and statements
23. Commit blocks
24. Handlers
25. Decisions and dual implementations
26. Protocols
27. Projections and policy
28. Lexical structure, keywords, operators
29. Grammar
30. The core calculus
31. Compiler diagnostics

**Part V. Semantics and runtime**
32. The journal
33. Determinism and replay
34. Gates as suspensions
35. Compensation
36. Concurrency
37. Failure taxonomy
38. Triggers
39. Scale
40. Versioning and migration

**Part VI. Governance**
41. The authority lattice
42. Earned autonomy
43. Approval as evidence
44. Precedent and generalization boundaries
45. Evidence quality
46. Separation of duties
47. The security model

**Part VII. Value**
48. The value hypothesis
49. Measurement and attribution
50. What may be billed
51. Portfolio semantics

**Part VIII. The model layer**
52. Why the language makes small models sufficient
53. The tier map
54. PSM, the process foundation model
55. Cartridges
56. The gate model and the decision theory of asking
57. Reconciliation, anomaly, and forecasting
58. Playbook synthesis
59. The compiler as a data generator
60. Routing
61. Learning from execution
62. Censored evidence and randomized gates
63. Calibration, drift, and the loop into governance
64. What it costs over time

**Part IX. Capability and agents**
65. The capability catalog
66. Capability gaps and the four rungs
67. Evaluation sets and admission
68. Cross-tenant gap aggregation

**Part X. Interoperability, tooling, and practice**
69. Importing BPMN and DMN
70. Exporting
71. Tooling
72. Writing Crux with a model
73. Style and idiom

**Part XI. Worked examples**
74. Eight programs, explained

**Part XII. Guarantees, moats, and patents**
75. What the language guarantees
76. Moats
77. Patent candidates

**Part XIII. Adoption**
78. Where the platform is today
79. Build sequence
80. Open decisions
81. Acceptance assertions
82. Glossary

---

# Part I. Foundations

## 1. What Crux is

Crux is a language for describing what a business does, and a runtime that carries out those descriptions with money, suppliers, employees, and regulators on the other end.

A Crux program says what should be true, over which entities, when to act, what may be done, what it is worth, and what happens when reality disagrees. The compiler turns that into a typed, signed, reversible program. The runtime executes it durably, pausing exactly where a human decision is required and nowhere else, and records enough evidence that the outcome can be measured, billed, disputed, and replayed.

The name comes from the property the language exists to compute. Every process has a crux: the point where the world changes and cannot be unchanged. Before it, everything can be abandoned with no external trace. After it, a supplier has been told, a payment has been instructed, a shipment has left. Crux finds that point by construction and puts the human decision there.

Four things distinguish it from every process notation currently in use.

**Effects are typed.** Every operation carries what it does, whether it can be undone, how far it reaches, what it costs, and what it requires of the actor. Effects compose, and the composition is where the interesting properties come from.

**Actors are not.** A task never says "human step" or "robot step." It carries an authority requirement, and dispatch resolves that requirement against what this tenant's system has earned the right to do. The same signed program gates every commitment in a new tenant and runs unattended in a mature one.

**Knowledge is graded.** A ledger fact, a model's belief, and a forecast's distribution are three different types. A belief cannot become a fact by assignment. This is checked, not advised.

**Value is part of the signature.** A program that cannot say what it is worth, against what baseline, measured how, does not compile.

## 2. Why a new language

### 2.1 What already exists

Business process notation is a mature field with a long history and one important lesson buried in it.

The Business Process Management Initiative published BPML version 1.0 in January 2003, with an abstract execution model founded on the pi-calculus. It was the most theoretically serious business process language anyone shipped. It lost. IBM, Microsoft, BEA, SAP, and Siebel backed BPEL4WS, which was simpler and vendor-supported. BPMI merged into the Object Management Group in 2005 and BPML was formally deprecated in 2008. BPEL itself is now legacy. BPMN 2.0 arrived in January 2011, gaining execution semantics and an XML interchange format alongside the diagram, reached version 2.0.2 in January 2014, and is ratified as ISO 19510. Decision Model and Notation covers decision tables, Case Management Model and Notation covers cases, and the Object Management Group bundled the family as BPM+ in 2022.

In parallel, the durable execution engines solved the reliability problem: Temporal, Cadence, AWS Step Functions, Azure Durable Functions, and the checkpointing layers in agent frameworks all give crash-safe resumption, deterministic replay, retries, timers, and guidance on saga compensation.

Through 2025 and 2026 a third family appeared, aimed at agents: declarative agent workflow specifications with portability across runtimes, agent scripting languages with deterministic expressions and transitions, governed JSON and YAML workflow definitions that predate the agent wave, and research systems exploring explicit control flow with typed steps and checkpointing. That family has correctly rediscovered that every side-effecting node needs an idempotency story and that a workflow specification without compensation is fine right up until the first partial failure in production.

### 2.2 Why none of it is enough

The two lessons from the BPML story apply directly.

The first is that formal elegance does not win adoption; distribution does. Crux is not proposed as an industry standard and should not be pitched as one. It is an internal language for one platform, and its adoption problem is solved by the fact that the platform controls both the writer and the reader.

The second lesson is the interesting one. BPML lost partly because it solved a problem that did not yet hurt. In 2003 the process author was a person drawing boxes, and a person drawing boxes does not need a type system, because they already know that canceling a purchase order after the supplier has read the email does not restore the world. That knowledge lived in the author's head. The notation did not have to carry it.

That assumption has now failed. The author is a language model working from a sentence typed into a box by a bakery owner. The model does not know what cannot be undone, and it will produce a plausible, well-formed, confidently narrated process that sends the email before the approval. Every existing notation will accept that program, because none of them can express the property that would reject it.

**A type system is how model-generated processes become safe at scale.** Types are the only mechanism that scales review to the volume of programs an agentic platform generates, because types are checked by a machine, uniformly, on every program, without a person in the loop. That is the argument for building a language rather than adding fields to a workflow schema.

The specific gaps, stated against each family:

| Family | What it gives | What it cannot express |
|---|---|---|
| BPMN, DMN, CMMN | Notation, execution semantics, interchange, decision tables, wide tool support | No type system. Compensation is optional and unchecked. No reversibility, authority, value, provenance, or cost. Whether a task is human or automated is drawn into the diagram, so it is a design-time decision. |
| BPEL, XPDL | Executable service orchestration | Legacy, service-call oriented, same absences. |
| Durable execution engines | Crash-safe resumption, deterministic replay, retries, timers | The program is a function in a general-purpose language, so nothing about it is statically analyzable. You cannot compute a commit frontier, an aggregate exposure, or a cost bound from arbitrary code. Governance can only be a runtime interceptor, which is too late. |
| Agent workflow specifications | Declarative definitions, portability, deterministic expressions, subagents | Configuration formats with control flow: the right shape, the wrong depth. None can refuse a program on the grounds that it would do something irreversible before anyone said yes. |
| Rule engines | Fast, checkable decisions | No process, no state, no time. |

### 2.3 What Crux carries that none of them do

1. Reversibility as a type-level effect, so the commitment point is computed rather than authored.
2. Actor-agnostic tasks, so who acts is resolved at dispatch against earned authority.
3. Fact, belief, and prediction as distinct types, so a model's guess cannot become a system-of-record truth by assignment.
4. A value hypothesis in the program's signature, so an unmeasurable process does not compile.
5. Provenance taint as a lattice-valued effect, so text from a supplier's PDF can never buy autonomy.
6. Standing intents over entity sets, so the runtime subscribes rather than instantiates and cost scales with change rather than with population.

## 3. Three objects that are not the same thing

Most process tooling collapses three different objects into one text box, and the collapse is the source of a surprising amount of confusion.

**The errand.** "I need to order ten pounds of flour." One instance, no trigger, no repetition, complete when it is complete. Nobody wants an automation for flour. They want flour.

**The automation.** A repeatable program with a trigger, a scope, a failure policy, and an owner. "When cover on any baking input falls below two weeks, raise a purchase order with the preferred supplier and tell the kitchen lead."

**The process installation.** "Run my procurement." A catalog operation that installs a family of automations, records, projections, and roles together, with a compensation if it is backed out.

These differ in lifecycle, governance, pricing, and failure mode. Crux expresses all three, and the difference is one clause:

```crux
scope single                                    -- errand
scope each item in Inventory where …            -- automation
install procurement.core with …                 -- process installation
```

Everything else about them is identical, which is the point. An errand that repeats becomes an automation by changing its scope clause, and the platform proposes that change when it sees the repetition.

## 4. The crux

The central idea, in plain language before the formalism.

Some things you do can be undone completely. Drafting a purchase order, reserving stock, computing a forecast, ranking three quotes. Some things can be undone on your own books but not in the world. Canceling a purchase order the supplier already read restores your ledger and not their production schedule. Some things cannot be undone at all. An email sent, a payment instructed, goods dispatched.

Give each operation in the catalog a class:

- **R0** self-reversing. Idempotent internal write, invisible outside.
- **R1** compensable. A defined inverse fully restores the prior state.
- **R2** partially compensable. An inverse exists but leaks.
- **R3** irreversible.

Now the part that people get wrong. Reversibility is not a property of an operation alone. It is a property of an operation's position in a process. If step three raises a purchase order (R1) and step seven emails the supplier (R3), then after step seven runs, step three's compensation no longer restores the world. Irreversibility propagates backward.

The **crux** of a process is the cut separating the region that can be abandoned with no external trace from the region that cannot. The compiler computes it. The human decision goes there, and nowhere else.

This is why the flour errand should read: "I have checked stock, priced three suppliers, and prepared the order. Placing it is the point of no return. Approve?" It should not pause on a step whose label happened to contain the word "approval," which is what happens when governance is derived from text.

Two consequences follow immediately, and both are load-bearing.

**Renaming cannot change governance.** Authority derives from signed operation identity in the catalog, never from prose in the process. A program can be renamed, translated into another language, or regenerated from scratch by a model, and its authority requirement is identical.

**Aggregate exposure is checkable.** A process composed entirely of individually permitted steps can produce an aggregate effect that would not be permitted. Ten purchase orders of nine hundred dollars each are not ten separate decisions when the ceiling is a thousand. The compiler sums exposure across the post-crux region and checks the total.

## 5. A first program

The complete flour reorder, then a line-by-line reading.

```crux
process reorder_baking_inputs v3
  scope    each item in Inventory where category == "baking"
  trigger  when cover(item) < 14.business_days
           debounce 2.days
  outcome  cover(item) >= 14.business_days within 5.business_days
  owner    role("operations_lead")
  budget   cost <= 0.35.usd per run, exposure value <= 8000.usd per run

  value
    metric         procurement.stockout_hours, procurement.expedite_fees
    expression     stockouts_avoided * 850.usd + expedite_avoided
    baseline       last 90.days
    counterfactual shadow_twin
    attribution    sdid
    lag            30.days
    class          realized
  end

  assess
    let on_hand   = fact   Inventory.on_hand(item)
    let usage     = belief Forecast.weekly_usage(item)
    let velocity  = assert usage confidence >= 0.85
                      else gate reason "usage forecast is not confident enough"
    let target    = velocity * 3.weeks
    let shortfall = target - on_hand
    when shortfall <= 0.units: complete "already covered"
  end

  source
    let quotes = over each s in preferred_suppliers(item) bound 5
                   ask Supplier.quote(s, item, shortfall)
                   timeout 8.business_hours default skip
    require count(quotes) >= 1 else escalate to owner
    let best = decide choose_supplier(quotes, policy: tenant.sourcing_policy)
  end

  commit
    let po = act erp.purchase_order.create(
               supplier: best.supplier, item: item,
               qty: shortfall, price: best.unit_price)
    act messaging.notify(role("kitchen_lead"), template: "reorder_placed", ref: po)
  end

  on failure  compensate in reverse, then escalate to owner
  on timeout  72.hours escalate to role("owner"), then abandon
  on conflict retry 2 times, then route to exception("inventory_contention")
end
```

Reading it:

`scope each item in Inventory where …` makes this a standing intent over a set, not a single run. The runtime does not create one instance per item. It subscribes.

`trigger when …` is a predicate over projections, evaluated incrementally as the ledger changes. `debounce` prevents a value oscillating across the threshold from firing repeatedly.

`outcome` is a predicate, not a description. This is what lets the runtime know the process is done, what lets the shadow lane compute a counterfactual, and what lets the program be recompiled later without asking the owner anything again.

`budget` binds both compute cost and exposure. Both are checked at compile time against bounds the compiler derives, so a program that could exceed either does not compile.

The `value` block is required. Without it there is no invoice, and a platform that bills on documented value cannot ship processes whose value is undocumented.

`assess` reads facts, obtains a belief from a forecasting model, and converts that belief into a fact only by asserting a calibrated threshold. Absent sufficient confidence, it gates rather than guesses.

`source` fans out to at most five suppliers, with a per-branch timeout and a default. The bound of five is not decoration; without a static bound the program does not compile.

`decide` is an interface, not an implementation. It may be answered by a language model today and by a synthesized decision table next quarter, with the switchover governed by measured equivalence.

`commit` is the crux. The compiler proves that no operation of class R2 or worse appears anywhere outside this block. Everything above it runs freely, which in a mature tenant means most of the work happens with nobody watching.

The handlers are mandatory for any process that writes. What happens when this fails is not an afterthought in Crux; the grammar refuses to accept a program that does not say.

**The mental model that makes this fast to teach:** the `commit` block is to reversibility what an `unsafe` block is to memory safety. A small, explicit, auditable region where the dangerous thing is permitted, and everywhere else proved clean.

## 6. From a sentence to a running automation

Five stages, each producing a typed artifact, each refusable with a reason.

```
Intent  →  Goal  →  Plan  →  Proof  →  Authority  →  Runs  →  Value
```

**Intent.** Five doors, all producing the same object, differing only in provenance and taint: a person describing what they want, a discovery mined from ledger events, a signed catalog template, an observation of repeated manual work, or a delegation from another workspace.

**Goal.** Intent is normalized into a typed Goal Statement: kind, outcome predicate, trigger, scope, constraints, exception policy, value hypothesis, owner, provenance. Fields are pre-filled from the tenant's own records and confirmed in one sentence rather than collected through a form. A fourteen-question intake is a confession that the system does not know its tenant.

**Plan.** Capability resolution runs first and produces a readiness report: what can be done now, what needs a binding, what has no operation at all. Then compilation to Plan IR, frontier computation, exposure bounding, compensation checking, and signing into an immutable manifest.

**Proof.** A newly signed process does not run. It shadows: the full graph with every writing operation replaced by a fully reversible record of the intent, producing a counterfactual arm and an evidence record per authority cell.

**Authority.** At dispatch, each gate resolves against the authority lattice rather than against the program. The program does not change as a tenant matures; the resolution does.

**Runs and value.** Execution is journaled and replayable. Completed runs post value claims with their measurement method, and only measured, confidence-gated claims reach an invoice.

---

# Part II. The type system

## 7. Fact, belief, and prediction

Three kinds of value, and they do not interconvert silently.

| Kind | Written | Source | Carries |
|---|---|---|---|
| Fact | `Fact<T>` | Ledger read, projection query, deterministic computation over facts | Value, as-of time, provenance |
| Belief | `Belief<T>` | Any model call | Value, confidence, calibration reference, taint |
| Prediction | `Pred<T>` | Forecasting models | Distribution, horizon, calibration reference |

Bare `T` in a signature means `Fact<T>`. The other two are always written.

**The rule that matters: a belief becomes a fact only by passing a gate or by asserting a calibrated threshold.** Writing a belief into the ledger without one of those is a type error.

Confidence forms a lattice with a bottom element, `uncalibrated`. Statistical models bound to a live calibration curve return real confidence. Language and perception models return `Belief<T>` with confidence `uncalibrated`, always, with no override anywhere in the language.

Since `uncalibrated` satisfies no numeric threshold, the design position that calibrated probability comes from statistical models and never from language models stops being a policy and becomes a typing rule.

```crux
let cover  = fact   Inventory.weeks_of_cover(item)     -- Fact<Duration>
let usage  = belief Forecast.weekly_usage(item)        -- Belief<Quantity>, calibrated
let intent = belief Reader.extract_intent(email)       -- Belief<Intent>, uncalibrated

assert usage  confidence >= 0.85                       -- Fact<Quantity>
assert intent confidence >= 0.85                       -- error E204
```

The compiler's answer to the second line names the model class and the reason, and suggests the repair, which is a gate:

```
E204: cannot assert a calibrated threshold against an uncalibrated belief.
  `intent` comes from Reader.extract_intent, a Tier 1 language model.
  Language model outputs are always uncalibrated.
  Repair: replace with `gate on intent reason "…"`, or route the value
  through a Tier 0.5 adjudicator that carries a calibration curve.
```

Predictions never collapse to a point silently. `Pred<Quantity>` supports `quantile(p)`, `mean`, `interval(lo, hi)`, and `sample(n)`, and using a `Pred` where a `Quantity` is required is an error naming which reduction was intended. Inventory decisions are quantile decisions, and a language that let a forecast decay into its mean would compile programs that are wrong in ways nobody can see.

## 8. Base types

**Entities.** `Ref<Supplier>`, `Ref<PurchaseOrder>`, `Ref<Employee>`. A reference carries its entity class, and entity class is one of the dimensions of the authority lattice, so entity typing is load-bearing for governance rather than merely tidy. References are opaque: there is no way to construct one from a string except through a resolver that returns `Belief<Ref<T>>`.

**Quantities.** Dimensioned numbers. `10.lb`, `48.units`, `2.pallets`. Dimensional analysis is checked. Adding pounds to units is an error. Multiplying a quantity by a rate produces the dimensioned result.

**Money.** Carries currency. `850.usd`, `640.eur`. Adding across currencies is an error. Conversion requires a rate with an as-of date, and the rate is itself a `Fact`, so a converted amount inherits the provenance of the rate that converted it.

**Time.** Instants, durations, and intervals, each explicit about the clock:

- `wall` for real time.
- `business` for the tenant calendar, with holidays, cutoffs, and site variations.
- `ledger` for event time, which is what replay uses.

`5.business_days` and `5.days` are different types and do not unify. Every payment term ever written depends on the difference.

**Absence.** There is no null. Absence is `Missing<T>` with a reason drawn from a closed set: `never_recorded`, `not_applicable`, `pending`, `redacted`, `expired`. "The supplier has no lead time recorded" and "the supplier's lead time is zero" are different facts, and conflating them is how automations order the wrong quantity. Using a `Missing<T>` where `T` is required is an error; the repair is a `when` arm or a default.

```crux
let lead = fact Supplier.lead_time(s)
when lead is missing(never_recorded): use tenant.default_lead_time
when lead is missing(pending):        wait for Supplier.lead_time(s) until 2.days else escalate
```

**Records and enumerations.** Structural records with named fields, and closed enumerations declared in the catalog. Both are nominal at the boundary and structural inside a process, which keeps process code short without letting a process invent a record shape the ledger cannot store.

## 9. Expressions and the standard library

Expressions are total, deterministic, and side-effect free. Anything that can fail is not an expression: it is a statement with a recovery. This is why the language can guarantee that `derive` nodes never need retries.

Operators, in precedence order from tightest:

```
.  field access and call
unary -  not
*  /
+  -
< <= > >= == != is
and
or
```

There is no ternary, no exception throwing, and no early return from an expression. Conditional value selection uses `when` arms, which are exhaustive.

The standard library is deliberately small and grows through the catalog rather than through the language.

| Area | Functions |
|---|---|
| Collections | `count`, `sum`, `min`, `max`, `sort_by`, `first`, `filter`, `map`, `group_by`, `any`, `all` |
| Money and quantity | `abs`, `round_to`, `convert(rate)`, `allocate(weights)` |
| Time | `add`, `diff`, `truncate_to`, `business_days_between`, `next_business_day`, `period_of` |
| Prediction | `quantile`, `mean`, `interval`, `sample` |
| Text | `normalize`, `similarity`, `template` |
| Statistics | `percentile`, `median`, `stddev`, `trend` |

`allocate` deserves a note because it is the function most often written badly by hand. Splitting an amount across weights while preserving the total exactly, with a deterministic rule for the remainder, is a place where naive rounding loses cents and reconciliation later loses hours.

Comments are `--` to end of line. There is no block comment, because block comments in a language a model writes create a hiding place.

## 10. Selectors and collections

A selector describes a set of entities without enumerating it.

```crux
Inventory where category == "baking" and site == tenant.primary_site
Supplier  where is_preferred and on_time_rate >= 0.9
Invoice   where status == open and age > 45.days
```

Selectors are compiled into subscriptions rather than queries when they appear in a `scope` clause, which is the mechanism described in section 39. In an expression position they are evaluated as bounded queries and require a limit.

Collections are ordered and immutable. There is no mutation anywhere in the language. A process that needs an accumulating result folds over a collection:

```crux
let total = sum(over each line in invoice.lines: line.amount)
```

Iteration in statement position is the `over` construct and requires a bound. Iteration in expression position is folding over an already-materialized collection, whose size is known, so no bound clause is needed.

---

# Part III. The effect system

This is the center of the language. Everything that makes Crux different from a workflow schema lives here.

## 11. The effect record

Every operation carries a six-component effect, declared in the catalog, checked at signing, composed by the compiler.

```
ε = ( kind          : read | write | emit | infer | derive
    , reversibility : R0 | R1 undo op | R2 undo op | R3
    , exposure      : { entities : ℕ, value : Money, counterparties : ℕ }
    , taint         : ⊥ | derived | untrusted
    , authority     : requirement over (operation, entity class, value band, counterparty class)
    , cost          : [lo, hi]
    )
```

A process's effect is the composition of its nodes' effects under the rules in section 13. Nothing in a process may declare its own effect; a process may only assert what it expects, and the compiler checks the assertion against the catalog. Truth about effects lives in one place, signed, and that is what makes governance survive refactoring.

## 12. Reversibility

| Class | Meaning | Example |
|---|---|---|
| **R0** | Self-reversing. Idempotent internal write, invisible outside the tenant. | Setting a cached projection, tagging a record |
| **R1** | Compensable. A defined inverse fully restores the prior state. | Creating a draft purchase order, reserving stock, opening a case |
| **R2** | Partially compensable. An inverse exists but leaks. | Canceling a submitted order the counterparty has seen; reversing a posted journal entry in a closed period |
| **R3** | Irreversible. | Email sent, payment instructed, goods dispatched, regulator notified, credential issued |

An R1 or R2 declaration must name its inverse operation, and the compiler checks that the inverse exists, is itself no worse than R1, and accepts the output of the operation it undoes. An inverse that is itself irreversible is not an inverse.

Two additional attributes travel with reversibility and matter to gate policy:

**Externality**: `internal`, `counterparty_visible`, `financially_binding`, `regulator_visible`. Two operations can share a reversibility class and differ enormously in what a mistake means.

**Detection latency**: how long before an error would surface on its own. An error detectable in an hour is a different risk from one that surfaces at the annual audit, even at the same reversibility.

## 13. Composition and backward propagation

Reversibility does not compose upward by taking a maximum. It propagates backward.

Let `r(n)` be the declared reversibility of node `n` and `desc(n)` its causal descendants in the plan graph.

```
er(n) = R2 ⊔ r(n)   if ∃ d ∈ desc(n) with r(d) ⊒ R2
      = r(n)        otherwise
```

The reasoning is concrete. Node three raises a purchase order and node seven emails the supplier. Canceling the order still works on your ledger. It does not retract the supplier's attention, their production slot, or their expectation. Node three's compensation was complete before node seven existed and is partial afterward.

Effective reversibility is therefore a property of position, not of the operation alone. This is why no catalog of per-action risk scores produces the right answer, and why every product that assigns risk per action and gates on the score is wrong in a specific and predictable way.

The other five components compose more simply:

| Component | Sequential | Parallel | Bounded iteration by k |
|---|---|---|---|
| kind | union | union | union |
| exposure | componentwise sum | componentwise sum | k times the body |
| taint | lattice join | lattice join | join |
| authority | join of requirements | join | join, with exposure scaled |
| cost | interval sum | interval sum | k times the body |

## 14. The commit frontier, formally

The **commit frontier** of a plan graph `G` is the edge cut entering the earliest nodes whose declared reversibility is R2 or worse:

```
F(G) = { (m,n) ∈ E : r(n) ⊒ R2  ∧  ∀ a ∈ anc(n). r(a) ⊏ R2 }
```

Everything upstream of `F(G)` is abandonable with no external trace.

The `commit` block in surface syntax is the author's declaration of where the frontier is. The compiler computes the true frontier and checks that the declaration matches. A mismatch is an error naming the leaking node. This is the same relationship as between a type annotation and inference: the annotation is checked, not trusted, and its value is that a human or a model has to say what they think is true.

Graphs with independent branches have multiple frontiers, and each gets its own gate. An `over` node's body carries the frontier of the body multiplied by the fan-out, which is exactly the exposure figure a person needs in order to approve once instead of forty times.

## 15. Radius, and why fan-out must be bounded

Exposure is a commutative monoid under componentwise addition with identity `{0, 0.usd, 0}`.

```
exposure(over each x in S bound k: c) = k ⊗ exposure(c)
```

**Unbounded fan-out does not compile.** A process iterating over a collection whose size the compiler cannot bound is rejected. The repair is a literal bound, a bound expression evaluable from facts, or `bound unlimited`, which carries an authority requirement no tenant holds by default and whose every use is a visible ceremony.

This single rule prevents the most expensive category of automation accident, which is not a wrong decision but a correct decision applied four hundred thousand times.

Aggregate exposure across the post-frontier region is checked against the authority grant at compile time, and against a rolling accumulation window at dispatch. That closes structuring: ten operations individually under a ceiling, summing above it, are refused.

## 16. Taint

A three-element lattice: `⊥` (trusted) ⊑ `derived` ⊑ `untrusted`.

Any value obtained from content the tenant did not author carries `untrusted`: supplier documents, inbound email, web content, connector payloads from third-party systems. Anything computed from tainted input inherits the join. Taint is monotone under every operation in the language.

Taint caps authority at the lowest autonomous level regardless of accumulated evidence. A process derived from mining a supplier's PDF cannot earn its way to unattended execution the way a hand-described process can, and no amount of successful history changes that.

Taint is cleared only by a named person ratifying a specific node in a specific version. Not the process. Not a class of nodes. Not in bulk. The ratification is recorded with the identity, the timestamp, and the manifest hash.

The reason this matters is a concrete attack. If a process's governance derives from text, and a model writes the text, and the model read a supplier's invoice, then a supplier can influence governance by choosing what to put in an invoice. Deriving governance from signed operation identity closes the direct path; taint closes the indirect one, where the untrusted content shapes which operations get chosen.

## 17. Authority as a requirement

A task never says who performs it.

Each operation's effect carries an authority requirement over the lattice `(operation, entity class, value band, counterparty class, actor class)`. At dispatch, the requirement is resolved against the tenant's current authority state, which was earned by evidence.

The same signed program therefore behaves differently across tenants and over time. In a young tenant every commit gates. In a mature tenant the same block runs unattended because the cell reached the required level. Nothing in the program changed. This is what lets one catalog of process definitions serve hundreds of millions of businesses at hundreds of millions of different levels of trust, which is not achievable by configuration because nobody will configure it.

A process may raise the floor and never lower it:

```crux
require actor human                     -- always gate, regardless of earned authority
require actor role("controller")        -- and specifically this role
require actor distinct_from(requester)  -- separation of duties
require actor co_sign(2)                -- two identities
```

There is no construct anywhere in Crux that lowers an authority requirement. That is a deliberate absence and it is checked by the grammar, not by review.

## 18. Cost

Each operation declares a cost interval covering compute and model tokens. Intervals sum sequentially and in parallel and multiply under bounded iteration, giving a compile-time cost bound for the whole process.

This makes `budget cost <= 0.35.usd per run` a checkable constraint rather than a runtime surprise, and it is only possible because iteration is bounded and expressions are total. A workflow written in a general-purpose language admits no such bound, which is why no durable execution framework can tell you what a workflow costs before it runs.

Cost bounds also feed routing. When a node's tier assignment would push a process over budget, the compiler reports which node and what the cheaper alternatives are, rather than silently choosing a worse model.

---

# Part IV. Language reference

## 19. Program structure

A Crux file contains declarations. Five kinds:

| Declaration | Purpose | Who authors it |
|---|---|---|
| `operation` | Capability catalog entry: signature, effects, reversibility, bindings | People, signed, versioned |
| `projection` | A named, typed view over the ledger that processes read | People, signed |
| `process` | An errand, automation, or installable process | People and models |
| `decide` | A decision interface with one or more implementations | People and models |
| `protocol` | A bilateral choreography between two workspaces | People, signed |

Namespacing is dotted and mirrors the catalog: `erp.purchase_order.create`, `procurement.reorder_baking_inputs`. There are no imports. A process refers to catalog entries by qualified name, and the manifest records the exact version of each, which is what makes a signed process immune to catalog drift.

Every declaration carries a version. Versions are opaque identifiers, conventionally `v1`, `v2`, and so on, and a manifest pins them exactly.

## 20. Operation declarations

The catalog is where truth about effects lives. Everything else trusts it.

```crux
operation erp.purchase_order.create v2
  input  ( supplier : Ref<Supplier>
         , item     : Ref<Item>
         , qty      : Quantity
         , price    : Money )
  output Ref<PurchaseOrder>

  effect        write(PurchaseOrder)
  reversibility R1 undo erp.purchase_order.cancel(result)
  exposure      entities 1, value qty * price, counterparties 1
  externality   counterparty_visible
  detect_after  1.business_day
  requires      scope("erp:purchasing:write")
  binds         connector category "erp"
  idempotent_on (supplier, item, qty, date_bucket(1.day))
  cost          [0.usd, 0.002.usd]
  owner         role("platform_capability")
end
```

Field notes:

`exposure` may be an expression over the inputs, which is how a per-call monetary figure is obtained rather than a static guess.

`binds connector category` is category-level rather than vendor-level, so the operation resolves against whatever connector the tenant actually has. A tenant with a different accounting system gets the same process definition with a different binding.

`idempotent_on` names the tuple from which the idempotency key is derived. Every writing operation must declare one. The `date_bucket` term is what stops a retry an hour later from creating a second order while still allowing a genuine reorder tomorrow.

`requires scope` is checked at readiness time against the acting identity's grants, and a missing grant is reported at design time with the exact grant needed, not discovered at three in the morning.

**Changing a reversibility class is a breaking change.** Every manifest that pins this operation fails re-signing until reviewed. Reversibility is a promise, and downgrading a promise has to be loud.

## 21. Process headers

```crux
process <name> <version>
  scope    …
  trigger  …
  outcome  …
  owner    …
  budget   …
  value … end
```

**`scope`** takes one of three forms:

```crux
scope single                                     -- one run, an errand
scope each item in Inventory where …             -- standing intent over a set
scope each (po, receipt) in Purchasing.matches   -- joined scope, declares its join key
```

The scope key is the shard key. Single-key scopes are shard-local and coordination-free. A joined scope makes its coordination cost visible in the text, which is the right place for it to be visible.

**`trigger`** is absent for errands and otherwise one of:

```crux
trigger when <predicate>                    -- conditional, incrementally evaluated
trigger every month on business_day(-1)     -- scheduled
trigger on Ledger.event(InvoiceReceived)    -- event
trigger on request                          -- human or agent dispatch
```

with optional `debounce <duration>` and `dedupe by <expression>`. A conditional trigger is not polled; section 39 explains what happens instead.

**`outcome`** is a predicate over projections with an optional deadline. It is what the runtime uses to know the process is complete, what the shadow lane uses to compute a counterfactual, and what makes a process recompilable without re-asking the owner anything.

**`owner`** is a role or identity, and it is the default escalation target.

**`budget`** binds cost, exposure, run duration, or gate count:

```crux
budget cost <= 0.35.usd per run,
       exposure value <= 8000.usd per run,
       duration <= 5.business_days,
       gates <= 1 per run
```

**`value`** is required and is covered in Part VII.

## 22. Blocks and statements

A process body is a sequence of named blocks. Block names are documentation and grouping; they carry no semantics beyond ordering and the boundary at which migration may occur.

### let

```crux
let x = <expression>
let x = fact   Projection.field(args)
let x = belief Model.task(args)
let x = pred   Forecast.series(args)
let x = decide <decision_name>(args)
let x = ask    Counterparty.request(args)
```

`ask` is a request to something outside the tenant with no commitment attached, which is why it is not an `act`. Asking a supplier for a quote is R0 in the sense that matters: withdrawing the request leaves no trace anyone will act on. Asking for a price commitment is not, and is therefore an `act`.

### act

```crux
[let x =] act <operation>(args) [expect <effect assertion>]
```

The only construct that changes the world. Its effect comes from the catalog. `expect` asserts what the author believes the effect is, and a mismatch is a compile error, which catches the case where a catalog operation changed underneath a process.

### require

```crux
require <predicate>       else <recovery>
require actor <spec>      else <recovery>
```

A guard. Predicate guards check business conditions. Actor guards raise the authority floor.

### assert

```crux
assert <belief> confidence >= <number> else <recovery>
```

The only route from belief to fact without a gate, and it works only against a calibrated confidence.

### when

```crux
when <predicate>: <statements>
when <value> is missing(<reason>): <statements>
otherwise: <statements>
```

Exhaustive. A `when` chain over a closed enumeration must cover it, and over an open predicate domain must have an `otherwise`. There is no silent fall-through.

### over

```crux
over each <ident> in <collection> bound <k>
  <statements>
[timeout <duration> default <recovery>]
end
```

Bounded fan-out with an optional concurrency limit `concurrency <n>`, defaulting to the connector's limit. Results are collected in scope order. The `bound` is mandatory.

### wait

```crux
wait for <event> until <duration> else <recovery>
```

A durable wait. It holds no worker, no connection, and no lock. Eleven days is as cheap as eleven seconds.

### complete, escalate, abandon

```crux
complete "<reason>"
escalate to <actor> [reason "<text>"]
abandon "<reason>"
```

Terminal statements. `abandon` is available only pre-frontier; after the crux the compiler rejects it and requires compensation.

### gate

```crux
gate reason "<text>"
gate on <belief> reason "<text>"
```

An explicit gate. Rarely needed, because the compiler places gates at the frontier, and this is for the cases where business judgment requires a checkpoint that reversibility does not.

## 23. Commit blocks

```crux
commit
  <statements>
end
```

Exactly zero or one `commit` block per branch of a process. The rules:

1. No operation with declared reversibility R2 or worse may appear outside a `commit` block. Violation is error E301, naming the node.
2. A `commit` block containing no R2-or-worse operation is a warning, not an error, since it is harmless and often reflects a plan that became safer.
3. `abandon` is not permitted inside or after `commit`.
4. Every `act` inside `commit` must have either a bound compensation or an explicit `irreversible` in its catalog entry.
5. The aggregate exposure of the `commit` block is checked against the process's `budget` and against the authority requirement.

Branching processes may have one `commit` per independent branch. The compiler reports the frontier for each.

## 24. Handlers

Mandatory for any process containing a write.

```crux
on failure    <recovery>
on timeout <duration> <recovery>
on conflict   <recovery>
on expiry     <recovery>
```

Recoveries:

| Recovery | Meaning |
|---|---|
| `compensate [in reverse]` | Walk compensations in reverse topological order |
| `escalate [to <actor>] [reason "…"]` | Raise to a person, with the run held |
| `abandon "<reason>"` | Terminate, pre-frontier only |
| `retry <n> times [backoff <spec>]` | Bounded retry |
| `gate [reason "…"]` | Convert to a human decision |
| `route to exception("<name>")` | Send to a named exception process |
| `skip` | Continue without this branch, valid only inside `over` |
| `complete "<reason>"` | Terminate successfully |

Recoveries chain with `then`: `compensate in reverse, then escalate to owner`.

`on expiry` governs what happens when a gate deadline passes with no decision. Pre-frontier the default is `abandon`; post-frontier the default is `escalate`, because abandoning after the world changed is not available. Expiry with no decision is itself a decision and is recorded as one, with the system as actor.

## 25. Decisions and dual implementations

```crux
decide choose_supplier (quotes: List<Quote>, policy: SourcingPolicy) -> Belief<Quote>
  by model   interpreter.sourcing
  by table   playbooks.choose_supplier.v7
  promote when agreement >= 0.995 over 3 windows on temporal holdout
  revert when input outside support
end
```

One interface, one or more implementations, an explicit promotion policy, and automatic reversion when inputs leave the observed support.

This is the cost-inversion mechanism expressed as a language construct rather than as platform behavior, which matters because it makes the switchover visible in the program, diffable in review, and testable in isolation. A tenant can see that a decision used to cost a model call, now costs a table lookup, and on which day it changed.

Implementations:

| Form | Tier | Returns |
|---|---|---|
| `by model <cartridge.task>` | 1 to 3 | Uncalibrated belief |
| `by table <playbook.ref>` | 0 | Fact, with an abstain outcome |
| `by statistical <model.ref>` | 0.5 | Calibrated belief |
| `by expression <expr>` | 0 | Fact |

A `by table` implementation that abstains falls through to the next implementation in declaration order. A rule list covering everything is a rule list that is wrong somewhere, so abstention is expected and is not a failure.

## 26. Protocols

Cross-workspace work is a different problem from single-tenant orchestration, and it is where a language earns its keep.

```crux
protocol rfq v1 between buyer, supplier
  buyer    -> supplier : Rfq(item, qty, need_by)
  supplier -> buyer    : Quote(price, lead_time, valid_until)
                       | Decline(reason)
  buyer    -> supplier : Accept(ref) | Withdraw
  supplier -> buyer    : Confirm(ref, promise_date) | Reject(reason)

  commit_point  at Accept
  expiry        Quote valid_until, then Withdraw
  joint_outcome recorded bilaterally at Confirm
end
```

Each side compiles its own endpoint projection, and the compiler checks that the two projections are compatible: every message one side may send, the other may receive, in an order that cannot deadlock.

Three things this buys. The commit point is declared once, so both sides compile the same frontier and neither can be surprised about when the deal became real. Expiry lives in the protocol rather than in one party's implementation, so a stale quote cannot be accepted by a buyer whose clock drifted. The joint outcome is written on both ledgers with matching references, which is what makes bilateral value attribution possible instead of two parties each claiming the same saved dollar.

A counterparty who does not run Crux is still transactable. The endpoint projection can be fulfilled by email, EDI, or a portal, with the protocol state machine tracking the counterparty's side from observed evidence. Inferred counterparty state is `Belief`, not `Fact`, which the type system already handles correctly.

A process declares which endpoint it implements:

```crux
process negotiate_supply buyer_side of rfq v1
```

## 27. Projections and policy

```crux
projection Inventory.weeks_of_cover v1
  over    Item
  reads   Inventory.on_hand, Forecast.weekly_usage
  yields  Duration
  as      on_hand / max(weekly_usage, 0.001.units) * 1.week
  refresh on Ledger.event(StockMovement), Forecast.published
end
```

Projections are the only thing processes read. There is no direct table access anywhere in the language, which is what makes the read surface stable across the underlying schema and what makes context projection deterministic rather than model-summarized.

Policy constants are data, not code:

```crux
policy tenant.sourcing_policy v4
  price_tolerance      0.03
  preferred_tolerance  0.08
  min_on_time_rate     0.90
  service_level        0.95
end
```

Policy is versioned and referenced by processes. Changing a policy does not require re-signing dependent processes, because a policy reference is a late binding, but it does record a policy change event that value attribution can see, since a metric shift after a policy change should not be credited to an automation.

## 28. Lexical structure, keywords, operators

Identifiers are lowercase with underscores. Type names and entity classes are capitalized. Qualified names use dots.

Literals:

| Kind | Form |
|---|---|
| Number | `42`, `3.14` |
| Quantity | `10.lb`, `48.units` |
| Money | `850.usd`, `640.eur` |
| Duration | `14.days`, `5.business_days`, `8.business_hours`, `3.weeks` |
| Text | `"quoted"` |
| Boolean | `true`, `false` |
| Reference | never literal; obtained from a resolver |

Keywords:

```
process operation projection protocol policy decide install
scope trigger outcome owner budget value end
each in where single of between
when otherwise is missing
let fact belief pred ask act decide expect
require assert actor
over bound concurrency timeout default
wait for until else
commit
on failure conflict expiry
compensate escalate abandon retry route exception skip complete gate
by model table statistical expression promote revert
input output effect reversibility exposure externality
detect_after requires binds idempotent_on cost
metric expression baseline counterfactual attribution lag class
send recv commit_point joint_outcome expiry
reads yields as refresh
and or not
```

The keyword list is small on purpose. A model writing Crux under grammar masking benefits from a vocabulary it can hold entirely, and every keyword is a place where a generation can go wrong.

## 29. Grammar

Abbreviated EBNF, sufficient to read every example in this document. The compiler's grammar is the source of truth and is what constrained decoding masks against.

```ebnf
program      = { declaration } ;
declaration  = process | operation | projection | protocol | policy | decision ;

process      = "process" ident version [ endpoint_cl ]
               scope_cl [ trigger_cl ] outcome_cl [ owner_cl ] [ budget_cl ]
               value_blk { block } { handler } "end" ;
endpoint_cl  = ident "of" ident version ;

scope_cl     = "scope" ( "single"
                       | "each" ident "in" selector
                       | "each" "(" ident { "," ident } ")" "in" selector ) ;
selector     = qname [ "where" expr ] ;

trigger_cl   = "trigger" ( "when" expr
                         | "every" period [ "on" occurrence ]
                         | "on" event_ref
                         | "on" "request" )
               [ "debounce" duration ] [ "dedupe" "by" expr ] ;

outcome_cl   = "outcome" expr [ "within" duration ] ;
owner_cl     = "owner" actor_spec ;
budget_cl    = "budget" constraint { "," constraint } ;

value_blk    = "value"
                 "metric" metric_ref { "," metric_ref }
                 "expression" expr
                 "baseline" window
                 "counterfactual" ( "shadow_twin" | "holdout" | "pre_post" )
                 "attribution" ( "sdid" | "dml" | "shapley" )
                 "lag" duration
                 "class" ( "realized" | "assurance" | "avoided_risk" )
               "end" ;

block        = ( ident | "commit" ) { stmt } "end" ;

stmt         = let | act | require | assert | when_chain | over
             | wait | gate | terminal ;

let          = "let" ident "=" rhs ;
rhs          = expr
             | "fact" qname "(" args ")"
             | "belief" qname "(" args ")"
             | "pred" qname "(" args ")"
             | "ask" qname "(" args ")"
             | "decide" ident "(" args ")" ;

act          = [ "let" ident "=" ] "act" qname "(" args ")"
               [ "expect" effect_ann ] ;

require      = "require" ( expr | "actor" actor_spec ) [ "else" recovery ] ;
assert       = "assert" ident "confidence" ">=" number [ "else" recovery ] ;

when_chain   = "when" when_head ":" { stmt }
               { "when" when_head ":" { stmt } }
               [ "otherwise" ":" { stmt } ] ;
when_head    = expr | ident "is" "missing" "(" ident ")" ;

over         = "over" "each" ident "in" expr "bound" ( int | expr )
               [ "concurrency" int ]
               { stmt }
               [ "timeout" duration "default" recovery ]
               "end" ;

wait         = "wait" "for" event_ref "until" duration "else" recovery ;
gate         = "gate" [ "on" ident ] [ "reason" string ] ;
terminal     = "complete" string | "abandon" string
             | "escalate" [ "to" actor_spec ] [ "reason" string ] ;

handler      = "on" ( "failure" | "timeout" duration | "conflict" | "expiry" )
               recovery { "," "then" recovery } ;

recovery     = "compensate" [ "in" "reverse" ]
             | "escalate" [ "to" actor_spec ] [ "reason" string ]
             | "abandon" [ string ]
             | "retry" int "times" [ "backoff" backoff_spec ]
             | "gate" [ "reason" string ]
             | "route" "to" "exception" "(" string ")"
             | "skip"
             | "complete" string ;

actor_spec   = "role" "(" string ")" | "identity" "(" string ")"
             | "human" | "owner" | "requester"
             | "distinct_from" "(" actor_spec ")" | "co_sign" "(" int ")" ;
```

Four properties of this grammar are deliberate. It is small, so a model can hold it. It is keyword-delimited rather than indentation-sensitive, so generation is stable. Every construct that can fail carries a mandatory recovery, so the grammar makes "what happens when this goes wrong" unskippable. Nothing in it lowers an authority requirement.

## 30. The core calculus

The surface elaborates to thirteen forms. This is what the guarantees in Part XII quantify over, and it is small enough to reason about completely.

| Form | Meaning |
|---|---|
| `pure e` | Deterministic computation over facts |
| `read q` | Projection query, effect `read` |
| `infer m(e)` | Model call, produces `Belief` or `Pred`, effect `infer`, joins taint |
| `act o(e)` | Catalog operation, effect from the signed entry |
| `let x = c₁ in c₂` | Sequencing with binding |
| `par [c₁ … cₙ]` | Parallel with join, exposure adds |
| `over_k s c` | Bounded iteration, exposure multiplies by k |
| `case p₁ → c₁ ∣ … ∣ default → c` | Exhaustive branch |
| `gate γ c` | Authority checkpoint carrying requirement γ |
| `wait ω d c` | Durable wait with deadline and recovery |
| `try c catch c′ comp k` | Saga scope with compensation continuation |
| `fix_μ f. c` | Recursion with a decreasing measure μ |
| `send ℓ`, `recv ℓ` | Session-typed channel operations |

Two typing rules carry most of the safety.

```
Γ ⊢ c : τ ! ε        r(ε) ⊒ R2        γ ⊒ authority(ε)
──────────────────────────────────────────────────────  (COMMIT)
Γ ⊢ gate γ c : τ ! ε


Γ ⊢ e : Belief<T>    conf(e) ⊒ θ    θ ∈ Calibrated
──────────────────────────────────────────────────  (ASSERT)
Γ ⊢ assert e θ : Fact<T> ! { taint(e) }
```

`COMMIT` says an effect at R2 or worse is well-typed only under a gate whose requirement dominates the effect's authority need. There is no other rule that admits such an effect. Frontier soundness is therefore not a runtime check that could be bypassed; it is the absence of an alternative derivation.

`ASSERT` says belief-to-fact coercion requires a threshold drawn from the calibrated part of the confidence lattice. Language model outputs sit at `uncalibrated`, below every calibrated threshold, so no derivation exists. The only path from a language model's output into the ledger runs through a gate.

Elaboration is deterministic and documented. The same surface program under the same catalog versions produces a byte-identical core term, a byte-identical Plan IR, and a byte-identical manifest hash. Reproducible builds matter more here than they sound: the manifest hash is what every value claim and every audit record references.

Selected desugarings:

| Surface | Core |
|---|---|
| `when p: c₁ otherwise: c₂` | `case p → c₁ ∣ default → c₂` |
| `require p else r` | `case p → skip ∣ default → r` |
| `assert b θ else r` | `case conf(b) ≥ θ → pure val(b) ∣ default → r` |
| `over each x in S bound k: c` | `over_k S (λx. c)` |
| `commit { c }` | `gate γ_computed c` |
| `on failure compensate` | wraps the body in `try c catch (comp) comp k` |
| `let x = ask o(e)` | `act o(e)` where `o` is declared R0 |

## 31. Compiler diagnostics

Error messages are written for a model as much as for a person: each names the rule violated, the minimal repair, and where the relevant catalog declaration lives. This is not politeness. A model that receives a precise repair instruction repairs in one step; a model that receives "validation failed" does not, and the difference is the cost of the authoring loop.

A representative selection.

| Code | Condition | Message shape |
|---|---|---|
| E101 | Dimension mismatch | `cannot add Quantity<lb> to Quantity<units>` |
| E102 | Currency mismatch | `cannot add usd to eur; supply a rate with an as-of date` |
| E103 | Clock mismatch | `5.business_days and 5.days do not unify` |
| E110 | Missing not handled | `Supplier.lead_time may be missing(never_recorded); add a when arm or a default` |
| E204 | Uncalibrated assertion | `cannot assert a calibrated threshold against an uncalibrated belief` |
| E205 | Belief written to ledger | `act erp.purchase_order.create expects Quantity, got Belief<Quantity>` |
| E206 | Prediction collapsed | `Pred<Quantity> used where Quantity required; did you mean quantile(0.95)?` |
| E301 | Irreversible outside commit | `messaging.notify is R3 and appears in block "source"; move it into commit` |
| E302 | Missing compensation | `erp.stock_reserve is R1 with no declared inverse` |
| E303 | Declared frontier mismatch | `computed frontier enters at node "notify_supplier", not at the commit block` |
| E310 | Unbounded iteration | `over each s in Supplier has no bound; add bound <n> or an expression` |
| E311 | Exposure over budget | `post-commit exposure up to 42000.usd exceeds budget of 8000.usd` |
| E312 | Cost over budget | `worst-case cost 0.61.usd exceeds budget 0.35.usd; node "classify" is 0.42.usd` |
| E320 | Non-exhaustive when | `when chain over ReceiptStatus does not cover "disputed"` |
| E330 | Missing handler | `process writes but has no on failure handler` |
| E340 | Authority above grant | `aggregate exposure requires level A5; this tenant holds A3 for this cell` |
| E401 | Protocol incompatibility | `buyer may send Withdraw; supplier endpoint has no matching recv` |
| E402 | Unbounded recursion | `fix has no decreasing measure` |
| E501 | Missing value hypothesis | `process has no value block; add one or declare class assurance` |

Warnings, which do not block compilation:

| Code | Condition |
|---|---|
| W201 | Empty commit block |
| W202 | Gate placed where reversibility does not require one |
| W210 | Iteration bound far above observed collection size |
| W220 | Value hypothesis with a measurement lag longer than the trigger interval |
| W230 | Process reads a projection it never uses |

---

# Part V. Semantics and runtime

## 32. The journal

A run has no state outside its journal. Instance state is a fold over an append-only sequence of entries.

| Entry | Written when |
|---|---|
| `run_started` | Trigger fired, scope key bound |
| `node_started` | A node begins an attempt |
| `nondeterminism_resolved` | Wall clock read, random draw, external read, connector response, model call |
| `effect_committed` | An `act` succeeded, with the idempotency key |
| `gate_opened` | A gate reached, with its requirement and deadline |
| `gate_decided` | Approved, edited, rejected, or expired, with the full state at decision |
| `wait_armed`, `wait_fired` | Durable waits |
| `compensation_run` | A compensation executed, with its outcome |
| `run_terminated` | With a terminal status |

Three separately addressable objects, which most workflow implementations conflate at their cost: the **process version** (design artifact, immutable, signed), the **run** (one execution of one version), and the **node execution** (one attempt at one node, with an idempotency key).

Conflating the first two is the mistake that shows up as a status field on a draft. The moment a process runs twice, version 3 of the design and run 4,192 of version 2 need to be separately addressable, and a cursor stored in a parameters blob cannot do it.

## 33. Determinism and replay

Every source of nondeterminism goes through the runtime and is journaled. That includes model calls, which record the resolved prompt hash, the model and adapter versions, the sampling parameters, and the returned value.

Replay reads the journal rather than re-executing, so any run reproduces byte for byte at any later time.

This is not an engineering nicety. Value claims bill on outcomes, and a claim that cannot be reproduced is a claim that cannot survive a dispute. Deterministic replay of model calls is the difference between an audit trail and a log file.

Replay has three uses: debugging, audit, and off-policy evaluation, where a candidate policy is scored against historical runs before it is deployed anywhere near a tenant.

## 34. Gates as suspensions

A gate is a first-class suspension. Reaching one writes `gate_opened`, releases the worker, and arms a deadline. Nothing is held: no thread, no connection, no lock, no database transaction. Resumption is an event.

A gate carries its requirement, its deadline, its escalation chain, and its expiry action. Expiry with no decision is a decision and is recorded as one with the system as actor.

Gate state visible to the interface includes which node is waiting, what it is called, what it would do, the exposure if approved, and what happens if nobody answers. A queue entry that says only "pending review" tells the person nothing they need.

## 35. Compensation

A `try` scope collects compensations as its body commits effects. Failure walks them in **reverse topological order**, not reverse chronological order, since parallel branches have no chronological relationship worth honoring.

Compensation is itself effectful and can fail. A failed compensation ends the run as `unreconciled`, freezes the process, and raises to a person with the residue named exactly: what was committed, what was undone, what is still standing.

`unreconciled` is a status the platform displays. Hiding it is how automation products lose trust permanently, and treating compensation as infallible is a lie that surfaces on the worst possible day.

## 36. Concurrency

Entity writes take optimistic concurrency control on the entity version. A conflict is a typed outcome routed by the `on conflict` handler, which the grammar makes mandatory for any process containing a write. Two processes reaching for the same purchase order produce one success and one routed conflict, never a silent interleave.

Iteration is bounded at two levels: the static bound in the program, and a dynamic per-connector concurrency limit shared across the tenant, so a fan-out over four hundred items does not exhaust a rate limit the tenant's own staff are also using.

Scheduling is fair per tenant. One tenant's month-end close cannot starve another tenant's dispatch.

## 37. Failure taxonomy

| Failure | Runtime behavior |
|---|---|
| Transient connector error | Retry with backoff inside the node's budget |
| Permanent connector error | Fail the node, run the exception path, tell the owner the exact fix or grant needed |
| Model refusal or low confidence at an `infer` node | Route to the gate rather than guessing, and record a calibration event |
| Outcome predicate no longer holds mid-run | Abandon if pre-frontier, compensate if post-frontier |
| Authority demoted mid-run | Pre-frontier work completes into a draft, the gate holds, the owner is told the rules changed |
| Budget exceeded | Halt at a node boundary, report the budget as the reason |
| Compensation failed | `unreconciled`, freeze, escalate |
| Journal write failure | Halt immediately; a run whose journal is incomplete is not a run |

## 38. Triggers

Four trigger kinds, one governor.

**Conditional** triggers are predicates over projections. They are not polled. See section 39.

**Scheduled** triggers resolve against the tenant business calendar, so `every month on business_day(-1)` means what a controller means by it.

**Event** triggers subscribe to ledger event types with an optional filter.

**Request** triggers are human or agent dispatch.

The governor prevents three pathologies. **Storms**: a bulk import producing fifty thousand events must not produce fifty thousand runs, so dedupe windows and per-tenant run budgets apply. **Cycles**: process A writes, B triggers, B writes, A triggers. Cycle detection runs over the trigger graph across the whole tenant portfolio at signing time, and a run budget backstops what static analysis misses. **Cascades**: a process triggered by another process inherits the minimum authority of the chain rather than its own, which closes the path where a low-authority process launders its way to a high-authority effect.

## 39. Scale

The scalability claim needs to be precise, because every workflow vendor says "scales to millions."

### 39.1 The instance problem

A conventional engine instantiates. Ten million entities under a standing process means ten million process instances, each a row with state, each polled or timer-driven. Cost grows with population, and most of that population is idle at any moment. This is why process engines are deployed against thousands of cases rather than millions of entities, and why nobody runs one process per stock item per supplier.

The shape here is the opposite of what those engines were built for. Agent classes number in the low hundreds and fan out to instances in the millions, across a tenant base measured in hundreds of millions of businesses. Instantiation as the unit of work does not reach that scale at a price anyone will pay.

### 39.2 Subscriptions, not instances

A `scope each x in S where P` with `trigger when Q` does not create instances. It compiles to a subscription: an incrementally maintained view over the ledger event stream.

Trigger predicates compile into a discrimination network over event types and entity classes, in the family of Rete-style alpha and beta networks and differential dataflow operators. One ledger event enters the network and fans out to exactly the subscriptions whose predicates it can affect, determined structurally rather than by scanning. Predicate re-evaluation cost is proportional to the number of changed facts and the selectivity of the affected predicates, not to the number of entities in scope.

An instance materializes only when its predicate fires. Before that it costs nothing: no row, no timer, no memory. Ten million entities under a standing intent, of which forty cross a threshold today, cost forty instances today.

This inverts the cost model. Conventional engines pay for population; Crux pays for change. Across a fleet of small businesses, where the overwhelming majority of entities are quiet on any given day, that difference is the whole viability argument.

### 39.3 Sharding

The scope key is the shard key. A process scoped to `each item` keys on item, so all state, all journal entries, and all subscription evaluation for one instance land on one shard and need no coordination. Cross-entity work declares its join key, which makes the coordination cost visible in the program text rather than discovered in production.

Tenant is the outer partition, so tenant isolation is physical and noisy-neighbor effects have a boundary.

### 39.4 Design targets

Targets for ratification, not measurements. None of this has been benchmarked and none of it belongs in customer material until it has.

| Property | Target |
|---|---|
| Standing subscriptions per shard | 10⁶, with predicate evaluation cost independent of that count |
| Trigger latency, ledger event to gate opened, p99 | Under 2 seconds for shard-local predicates |
| Idle instance cost | Zero rows, zero timers |
| Journal write amplification | One entry per nondeterministic resolution, one per committed effect |
| Replay throughput | At least 10× live execution on journal-only replay |
| Compile time, 40-node process | Under 300 ms |

The last one is easy to overlook and hard to retrofit. The compiler sits inside the model authoring loop, so its latency is a product constraint rather than an engineering preference.

### 39.5 Long-lived instances

Instances that wait eleven days, or accumulate long journals, snapshot and compact. A snapshot is a signed fold with the journal prefix retained for audit and the working set trimmed. Compaction never discards gate decisions, committed effects, or compensation records, because those are the evidence corpus and the audit trail.

## 40. Versioning and migration

Long-running instances outlive their programs. This is where process engines usually fail quietly.

Every instance pins the exact manifest hash it started under, and that manifest pins its catalog operation versions. A running instance cannot be re-governed by an edit, which is the property that stops "someone changed the workflow" from becoming "the payment that was pending approval executed."

Publishing a new version requires a declared disposition for in-flight instances, and the compiler rejects a version without one:

```crux
process reorder_baking_inputs v4
  supersedes v3 with drain
```

| Disposition | Meaning | Requirement |
|---|---|---|
| `drain` | In-flight instances finish under the old version | Default |
| `migrate at boundary` | Move at the next block boundary | A total migration function over the old version's live bindings, checked for totality |
| `abort with compensation` | Terminate and compensate | Available only when all committed effects in the old version are R1 |

A catalog operation whose reversibility class worsens is a breaking change to every dependent manifest. Dependents do not silently adopt it; they fail re-signing until reviewed.

---

# Part VI. Governance

## 41. The authority lattice

Authority is state, not configuration. It is keyed on a cell:

```
(actor class, operation, entity class, value band, counterparty class)
```

Each cell holds a level:

| Level | Meaning |
|---|---|
| **A0** | Observe only. The system may compute and propose; nothing reaches a user. |
| **A1** | Suggest. Proposals surface, a person acts. |
| **A2** | Draft. The system prepares fully reversible artifacts; a person commits. |
| **A3** | Act with confirmation. The system acts on a single confirmation, batched where the exposure permits. |
| **A4** | Act with notification. The system acts and reports. |
| **A5** | Act silently, within band. Reported in aggregate. |

A gate resolves by comparing the operation's authority requirement, adjusted for the run's exposure and taint, against the cell's level. The result is pass, hold for a named approver, hold for co-signature, or refuse.

## 42. Earned autonomy

Cells move on evidence, and the movement is deliberately asymmetric.

**Promotion** requires k consecutive verified outcomes inside a single cell with no reversals, and expands one lattice dimension at a time. A cell that earned its level on one supplier does not carry that level to a new supplier until it has evidence there.

**Demotion** on one high-severity failure takes the entire dimension along which the cell most recently generalized. Trust is built one dimension at a time and lost a dimension at a time, which matches how any competent manager delegates.

**Hysteresis** prevents oscillation: a demoted cell requires more evidence to return than it did to arrive the first time.

**Decay**: a cell with no runs in a long idle period drifts down. An authority level is a claim about current behavior, and stale evidence does not support it.

**Taint ceiling**: a cell whose supporting evidence came from tainted plans cannot exceed A1 regardless of count.

**Calibration coupling**: a cell whose supporting model's calibration has degraded past threshold demotes automatically, without anyone deciding to intervene. This is covered in section 63 and it is one of the more important couplings in the design.

## 43. Approval as evidence

The most valuable data the platform generates is the record of a person deciding.

Every gate decision records: the full projected state at decision time, the node and its resolved expressions, the alternatives considered and their scores, the exposure, the decision, any edits made to the proposed action, the latency to decision, the identity and role, and the outcome once it settles.

That record is a labeled preference over an action, under full state, with a downstream verified outcome. A chat product cannot obtain this data because nothing it produces touches a ledger. It is simultaneously the training set for learning from execution, the input to precedent policy, and the audit trail behind the invoice.

**It cannot be backfilled.** A system that records only who approved is discarding the most valuable data it will ever touch, and the loss is permanent.

Three decision classes, not two. Approve, approve-with-edits, and reject. Collapsing edits into approvals destroys the signal that would have said what was wrong.

## 44. Precedent and generalization boundaries

When a person approves a purchase order for a particular supplier at a particular amount, the naive learning move is "purchase orders are approved." That is how automation platforms lose money.

A precedent raises autonomy only inside the lattice cell it was observed in. Expansion moves one dimension at a time and requires k confirmations inside the expanded region. A reversal collapses the most recent expansion and applies a cooling period.

The boundary must be explainable in one sentence, and that matters more than the mechanism: "You have approved eleven flour orders under five thousand dollars to this supplier. I will stop asking about those. I will still ask about new suppliers, other categories, and anything larger."

## 45. Evidence quality

Approval streams degrade. When median time-to-decision collapses, edit rate goes to zero, and approval rate goes to one, the person is clicking, not deciding. Learning from that stream teaches the system that everything it proposes is correct, which is exactly the failure that produces a large, confident, wrong action six months later.

Evidence quality is scored per approver and per cell on three signals: decision latency relative to that approver's own baseline for comparable exposure, edit rate, and post-hoc reversal rate. Below threshold, the cell stops accruing promotion evidence and the system says so plainly: "I am not counting these toward autonomy. They are being approved too fast to be reviews."

Two further controls. First, an **approval budget** per tenant per period, with the compiler's gate placement minimizing gate count subject to a risk constraint rather than pausing wherever a keyword appears. Second, **batch gates with explicit exposure**: forty orders approved in one action with the aggregate shown is an honest interaction, while forty separate clicks is a production line for rubber stamps.

Degraded evidence is excluded from training data as well as from promotion. A rubber-stamped approval is not a label.

## 46. Separation of duties

Gates carry an approver specification, not an approver.

```crux
require actor distinct_from(requester)
require actor role("controller")
require actor co_sign(2)
```

A process whose gate specification cannot be satisfied by any live identity in the tenant fails readiness at design time with the missing role named, rather than failing at the moment it matters.

Delegation is explicit, time-bounded, and recorded on both parties. A delegation that would create a self-approval path through two hops is refused, which is a graph reachability check over the identity and delegation graph rather than a rule about immediate identity.

## 47. The security model

The process plane is the largest attack surface the platform has, because it converts text into actions against real systems with real money.

**Injection into governance.** If governance derives from text and a model writes the text, then whoever influences the text influences governance. Discovery makes this worse, because it reads tenant documents, and a supplier invoice containing text shaped like a step label becomes an input to a governance decision. *Control:* authority derives from signed catalog operation identity, never from prose. This is the single most important control in the system and it is structural rather than procedural.

**Taint propagation.** Any node whose derivation touched untrusted content carries taint, transitively through the graph and across recompilation, capping authority at A1 until a person ratifies the specific node.

**Authority laundering.** Composing individually permitted steps into an aggregate that would not be permitted. *Control:* aggregate exposure computed across the post-frontier region at compile time and against a rolling window at dispatch.

**Confused deputy across processes.** Process A writes a record, process B triggers on it and acts with B's authority on data A controlled. *Control:* trigger provenance carries into the triggered run, and a process triggered by another inherits the minimum authority of the chain.

**Approval fatigue as an attack.** Flood the approver with low-exposure gates, then slip a high-exposure gate into the stream. *Control:* the approval budget, gate minimization, evidence quality scoring, and value-ordered presentation. The highest-exposure pending decision is always first, never chronological.

**Connector scope creep.** Quietly widening an existing connector's grant. *Control:* grants are per operation, not per connector, and widening one is a tenant-visible ceremony with its own record.

**Manifest replay.** A signed manifest safe under last month's catalog may not be safe under this month's. *Control:* manifests pin catalog versions, and a catalog version bump requires re-validation of dependents before their next run rather than silent adoption.

---

# Part VII. Value

## 48. The value hypothesis

A process that cannot say what it is worth does not compile.

```crux
value
  metric         procurement.stockout_hours, procurement.expedite_fees
  expression     stockouts_avoided * 850.usd + expedite_avoided
  baseline       last 90.days
  counterfactual shadow_twin
  attribution    sdid
  lag            30.days
  class          realized
end
```

| Field | Meaning |
|---|---|
| `metric` | Bound to a ledger projection, not free text. A metric that is not a projection cannot be measured. |
| `expression` | Per-run or per-period value, in the expression language, so it type-checks |
| `baseline` | The window and cohort the comparison runs against |
| `counterfactual` | `shadow_twin`, `holdout`, or `pre_post` with a synthetic control |
| `attribution` | Synthetic difference-in-differences, double machine learning, or Shapley when contested |
| `lag` | How long until the outcome settles |
| `class` | `realized`, `assurance`, or `avoided_risk` |

This blocks a category of processes whose value is real but hard to measure, such as compliance hygiene. They compile with `class assurance`, which is billable at zero and priced elsewhere. Saying so is better than pretending.

## 49. Measurement and attribution

The counterfactual is what makes a value claim causal rather than correlational, and there are only three honest ways to get one.

**Shadow twin.** The process runs in shadow alongside the live path, producing what it would have done. The delta between shadow and actual is the estimate. This is the strongest arm and the reason shadow is a permanent lane rather than a launch phase.

**Holdout.** A randomly withheld subset of the scope where the process does not run. Cleanest statistics, hardest sell to a customer paying for coverage, so it is used where the population is large and the per-entity value is small.

**Pre-post with synthetic control.** Where neither of the above is available, a synthetic control constructed from comparable entities or comparable tenants. Weakest, and labeled as such wherever it appears.

Attribution methods handle the case where the world moved for other reasons. Synthetic difference-in-differences for the standard case. Double machine learning where there are many covariates and the treatment assignment is not random. Shapley credit-splitting when several processes touch the same metric, because claimed values that co-occur cannot be summed.

That last point is where competitor return-on-investment dashboards fail an audit. Estimated savings per run multiplied by run count double-counts as soon as two automations touch the same cost line.

## 50. What may be billed

Three rules, and they are the difference between a pricing model and a dispute.

1. **Only `realized` class claims that pass their confidence gate reach an invoice.** A claim whose interval includes zero is not a claim.
2. **Modeled figures display and never bill.** They carry a Modeled label everywhere they appear, including in totals, which they are not included in.
3. **When two processes claim the same dollar in the same period, the Shapley split runs before either posts, and both claims shrink.**

Per-outcome pricing on homogeneous binary outcomes, such as a resolved support ticket, is comparatively easy and several vendors do it. Percentage-of-value capture across heterogeneous business processes requires causal attribution, which requires a counterfactual, which requires the shadow lane, which requires the authority lattice. The pricing model is what forces the architecture to be honest, and that is the actual competitive claim rather than any first-mover story.

## 51. Portfolio semantics

At fifty processes a tenant has an operating model whether or not anyone designed one. Six things are computed continuously across the tenant's signed manifests.

**Write conflicts.** Two processes with write authority over the same entity class under overlapping predicates. Static analysis finds these before they collide.

**Trigger cycles.** Detected over the trigger graph, with a per-tenant run budget as backstop.

**Duplicate coverage.** Two processes achieving the same outcome predicate by different paths. Propose a merge, or route the weaker to shadow and compare.

**Coverage against a denominator.** A process taxonomy gives the denominator, which makes "what am I missing" answerable: "You are automated across 34 of 106 process clusters. The twelve highest-value gaps are these, and seven need no new connectors."

**Aggregate exposure budget.** The sum of what all processes could do in a day without a person, in dollars and counterparties. A tenant should be able to set that number and have it enforced.

**Value roll-up with credit splitting**, so the portfolio total is defensible rather than the sum of optimistic parts.

---

# Part VIII. The model layer

## 52. Why the language makes small models sufficient

The usual framing of small language models is a compromise: accept less capability to save money. That framing is wrong here, and getting it right is the whole design of this layer.

**A type system is a capability reducer.** Every typed hole in a Crux program is a constrained output space, and the size of that space determines the model capability required to fill it reliably. The compiler carries the structure. The model fills holes.

| Regime | What the model emits | Output entropy | Capability needed |
|---|---|---|---|
| Free-form agent | An unbounded action sequence in prose, then a tool call | Effectively unbounded | Frontier scale |
| Untyped workflow builder | A JSON step list with free-text labels and guessed tool names | Hundreds of bits, mostly unconstrained | Large |
| Crux typed hole | `Belief<Quote>` selected from four candidates, grammar-masked | About two bits | Small |

The middle row is where every competing product sits, and it is why every competing product needs a frontier model on every run. The bottom row is where a one-to-three-billion-parameter cartridge is not a compromise but the correct instrument, because the task genuinely is a two-bit decision conditioned on structured state.

Three mechanisms do the reduction and they compound.

**Grammar masking removes syntactic error entirely.** The decoder is constrained to the Crux grammar, so invalid programs are unreachable rather than filtered. A small model with a constrained decoder produces valid syntax at the same rate as a large one, because the constraint does the work that scale was buying.

**Type checking converts generation into repair.** A model that proposes an irreversible send outside a commit block receives a compiler error naming the rule and the minimal fix. Repair is a much easier task than generation, and small models repair well when the message is precise. This is why section 31 exists.

**Retrieval removes the need to know anything.** Supplier lead times, tenant policy, price history, and precedent are retrieved and projected deterministically into the context. The model does not recall; it reads. Parameter count buys recall, and recall is the thing this system least needs from a model.

The published evidence for this shape is strong and comes from adjacent domains. Structured electronic health record foundation models have repeatedly shown that a small model trained on the right event stream beats general-purpose models on domain prediction. CLMBR-T-Base is 141 million parameters, twelve layers, hidden dimension 768, trained on roughly 1.8 billion clinical events drawn from 2.57 million records, and it is the reference baseline for structured clinical prediction. BEHRT was trained on 1.6 million patient histories, Med-BERT on 28 million patients, MOTOR on 55 million records for time-to-event prediction. A 2026 paper describes a multimodal event-sequence foundation model deployed in production at a large bank, unifying heterogeneous event sources into one chronological sequence with a next-event pretraining objective and lightweight task heads on top.

Two findings from that literature bear directly on cartridges. Adapting an off-the-shelf structured foundation model to a new hospital matched locally trained gradient boosting on full data while giving roughly a 13% improvement in the few-label setting. Continued pretraining on local data reached full-data gradient boosting performance with under 1% of the training examples, and was 60% to 90% more sample-efficient than training a local foundation model from scratch. That is the cartridge thesis with someone else's experiments behind it: pretrain once across the fleet, adapt cheaply per domain and per tenant, and expect the adaptation to need very little data.

## 53. The tier map

| Tier | What it is | Returns | Cost order |
|---|---|---|---|
| **0** | Deterministic code: expressions, decision tables, compiled playbooks, constraint solvers, matching algorithms | `Fact` | Microseconds, effectively free |
| **0.5** | Statistical models: gradient boosting, graph neural networks, isolation forests, temporal fusion transformers, matching models | `Belief` with **calibrated** confidence, or `Pred` | Milliseconds, fractions of a cent |
| **1** | Domain cartridges: one-to-eight-billion-parameter language and vision-language models with adapters, grammar-constrained | `Belief`, `uncalibrated` | Tens of milliseconds |
| **2** | Fleet models: mid-size general models for hard interpretation and ambiguous intent | `Belief`, `uncalibrated` | Hundreds of milliseconds |
| **3** | Frontier models: rare, for novel process design and adversarial review | `Belief`, `uncalibrated` | Seconds |

Binding to Crux node kinds:

| Node kind | Tier | Constraint |
|---|---|---|
| `derive` | 0 | Never a model |
| `read` | 0 | Projection query only |
| `infer` | 0.5 preferred, 1 to 3 on escalation | Only Tier 0.5 may return calibrated confidence |
| `decide` | 0 once a playbook is promoted, otherwise 1 to 3 | Dual implementation with equivalence-gated switchover |
| `interpret` | 1 to 3 | Grammar-masked, output always uncalibrated |
| `act` | Not a model | Catalog operation |

The rule that makes this hold is already in the type system. When someone asks whether a language model can post a journal entry here, the answer is not a policy, a prompt instruction, or a guardrail. It is that the program does not compile.

## 54. PSM, the process foundation model

PSM is the core representation and the piece most worth specifying, because everything else in this layer either reads its embeddings or is a specialist it routes around.

### 54.1 What it models

The tenant's ledger is a stream of typed business events. PSM is a decoder-only transformer trained on that stream with a next-event objective, in the same family as the event-stream models cited above, with differences that come from the domain.

### 54.2 Tokenization

This is where the design lives or dies. A business event is not a word, and forcing it through a text tokenizer discards everything that makes it predictable.

Each event becomes a small fixed number of tokens drawn from disjoint vocabularies, with learned embeddings summed per position:

```
event = ⟨ type, entity_class, entity_bucket, actor_class, counterparty_bucket,
          amount_bucket, qty_bucket, Δt_bucket, calendar_position, outcome ⟩
```

Four choices worth stating with their reasons.

**Amounts are quantile-bucketed per tenant per entity class, not log-binned globally.** A four-thousand-dollar purchase order is routine for a mid-market manufacturer and extraordinary for a bakery. Per-tenant bucketing makes the token mean "unusually large for you," which is the semantics every downstream head actually wants. Boundaries are recomputed on a schedule and versioned, because a bucketing change is a representation change and invalidates every calibration curve fitted on top.

**Time enters twice.** A bucketed delta since the previous event on the same entity, and an absolute calendar position: day of week, day of month, position relative to period close, fiscal quarter. Business processes are violently periodic, and a model that cannot see month-end is blind to a large share of the variance.

**Entity identity is bucketed, never memorized.** Entities appear as class plus a hashed bucket plus retrieved attributes, so the model learns "a supplier with this lead-time profile and this history" rather than memorizing a specific supplier. This is what lets one PSM transfer across tenants and what keeps tenant data out of shared weights.

**Outcomes are tokens.** Approved, rejected, reversed, disputed, paid late, returned. The outcome token is what makes PSM useful for predicting decisions rather than merely completing sequences.

### 54.3 Objectives

Multi-task on the same sequence, since single-objective next-event models learn the marginal and miss what matters.

1. **Next-event prediction.** Autoregressive cross-entropy over the joint, factorized across fields.
2. **Masked field infilling.** Mask fields within an event and reconstruct. This teaches that a purchase order to a supplier in this category, at this point in the month, at this quantity, implies a price range, which is the basis for anomaly detection later.
3. **Time-to-next-event as a hazard head**, trained with a censored likelihood rather than regression on observed gaps. The interesting sequences are the ones that have not finished yet; right-censoring is the normal case in a live ledger, and treating it as missing data biases every duration estimate short.
4. **Outcome head.** Predict the terminal outcome from a prefix. This is the transfer path to gate prediction.

Volatility-aware masking is worth testing early: fields with high coefficient of variation carry most of the information, and uniform masking under-samples them.

### 54.4 Scale

Design targets, deliberately small.

| Property | Target |
|---|---|
| Parameters | 100M to 400M, decoder-only |
| Context | 512 to 2,048 events, which is one to three years of history for most entities |
| Pretraining corpus | Fleet-wide event stream, entity-bucketed, tenant-anonymized |
| Adaptation | Continued pretraining per vertical, then per tenant, expected to need well under 1% of fleet volume |
| Serving | Viable without accelerators at the low end of the range, which matters because these calls happen on every node |

A 141-million-parameter model beating general-purpose models on structured clinical prediction is the existence proof, and business events are more structured than clinical ones, not less.

### 54.5 What PSM gives the rest of the system

| Consumer | Head or use |
|---|---|
| Gate prediction | Outcome head fine-tuned on the gate decision corpus |
| Anomaly scoring | Per-event negative log likelihood, a general detector requiring no labels |
| Duration and deadline prediction | Hazard head, with censoring handled correctly |
| Errand repeat detection | Sequence embeddings for clustering traces |
| Trigger suggestion | Which projections actually precede this event class |
| Playbook mining | Where the next-event distribution is nearly deterministic, a rule exists |
| Value baseline | Counterfactual continuation of the stream |

The last one deserves emphasis and a caveat. A next-event model conditioned on a prefix can roll out what would probably have happened. That is not a substitute for a randomized counterfactual and must never be billed on. It is a strong variance-reduction control for the difference-in-differences estimator, which means better intervals from the same number of runs, which means claims pass the confidence gate sooner.

## 55. Cartridges

**A cartridge is a signed, versioned bundle that specializes the model layer for a scope.**

| Component | What it is |
|---|---|
| Adapter set | Low-rank adapter weights over a named base model, per task head |
| Vocabulary extension | Domain tokens: unit codes, document types, account structures, industry terms |
| Grammar pack | The subset of the Crux grammar and the operation signatures this scope uses, for constrained decoding |
| Retrieval index | Embedded slice of the knowledge graph and the tenant's records, with the projection templates that fill context |
| Calibration curves | Per task head, per scope, with construction method and validity window |
| Evaluation set | Golden cases with a stated construction method, required for admission |
| Policy constants | Thresholds, service levels, tolerance bands, which are data rather than weights |
| Playbook tables | Promoted deterministic replacements, which are Tier 0 |

Three scopes, composed at serving time:

```
base model  +  domain cartridge  +  vertical cartridge  +  tenant overlay
    3B          procurement          food manufacturing     precedent index
```

Adapters compose by summation over disjoint or lightly overlapping low-rank subspaces, which works when ranks are small and the scopes are genuinely different subjects. Two adapters trained on the same task at different scopes must not both be loaded; the more specific wins and the more general is its initialization. Cartridge conflict is a real failure mode, and the registry resolves it rather than leaving it to the request.

The tenant overlay is the contentious one, and the position taken here is to **default to precedent retrieval rather than tenant weights**. A retrieved precedent index gives most of the personalization at none of the governance cost, whereas a tenant adapter is another model in the fleet that needs an owner, an evaluation set, a calibration curve, and a deprecation path. Tenant adapters are permitted where retrieval demonstrably fails, gated by the same admission process as any catalog artifact, and counted against a fleet ceiling so the population stays inspectable.

### 55.1 Serving economics

Adapter multiplexing is what makes thousands of cartridges affordable. One base model stays resident; adapters are small, swapped per request, and batched across heterogeneous adapters in a single forward pass. Rank-eight to rank-sixteen adapters on a three-billion-parameter base are single-digit to low tens of megabytes, so an adapter cache holds thousands and eviction is cheap.

Two further multipliers:

**Prefix caching pays for the layered prompt design.** The static layers, meaning the kernel, the class contract, the output contract, and the grammar, are identical across every call for a given class, so the key-value cache for that prefix is computed once and reused. The saving grows with how much of the prompt is static, which is most of it.

**Speculative decoding uses the cartridge as its own drafter.** When a node escalates to a larger model, the cartridge drafts and the larger model verifies. On the structured, low-entropy output that grammar masking produces, acceptance rates are high, because the constrained space is exactly where a small model agrees with a large one.

## 56. The gate model and the decision theory of asking

The most consequential model in the platform is the one that predicts whether a person would approve.

### 56.1 The model

Input: the projected state at decision time, the proposed action with resolved arguments, the effect record from the catalog, the cell's authority state, and the PSM embedding of the entity's recent history. Output: a calibrated probability that a competent approver would approve unchanged.

Architecture is a light head on frozen PSM embeddings concatenated with engineered features, trained with binary cross-entropy, then calibrated. Calibration is not a detail. The entire autonomy mechanism is a threshold on this probability, so a miscalibrated model does not produce slightly wrong autonomy; it produces autonomy at the wrong risk level while reporting the right one.

Calibration is isotonic regression on a temporal holdout, refit on a schedule per cell family, with expected calibration error tracked as a first-class metric. Temperature scaling is cheaper and works when miscalibration is monotone and smooth; isotonic handles the more common case where a model is overconfident in one region and underconfident in another.

Three labels, not two, because approve-with-edits is the most informative outcome in the corpus.

### 56.2 When to ask

This is selective prediction with an asymmetric cost structure, and the threshold is derivable rather than tunable.

Let `p` be the calibrated probability the action is right, `c_ask` the cost of asking (time, delay, and consumption of the approval budget), `c_err` the expected cost of acting wrongly, which is a function of the effect record rather than a constant, and `ρ` the residual error rate after human review, which is not zero.

```
E[cost | auto] = (1 − p) · c_err
E[cost | ask]  = c_ask + (1 − p) · c_err · ρ
```

Auto-execute when the first is smaller:

```
p  >  1 − c_ask / (c_err · (1 − ρ))
```

Worked example, illustrative numbers:

| Action | c_err | c_ask | ρ | Threshold p |
|---|---|---|---|---|
| Draft a reorder for an $80 item, R1 internal | $12 | $3 | 0.10 | 0.72 |
| Place a $4,200 order, R1 counterparty-visible | $260 | $3 | 0.10 | 0.987 |
| Post a $31,000 journal entry, R1 audit-visible | $2,400 | $6 | 0.15 | 0.9971 |
| Send a supplier a price commitment, R3 | $9,000 | $6 | 0.15 | 0.99922 |

Two results fall out that are not obvious from a prose statement of the policy. Cheap reversible actions should run unattended at surprisingly low confidence, because asking costs more than being occasionally wrong. Irreversible actions require confidence no model reaches on novel cases, which is the formal reason the crux gates by default rather than by preference.

The authority lattice and this threshold are the same mechanism seen from two directions. The lattice stores evidence that confidence in a cell has been reliable; the threshold converts confidence into a decision given what is at stake. Neither works alone.

### 56.3 Risk-coverage is the product metric

Plot the fraction of decisions handled without a person (coverage) against the error rate on those decisions (risk). Autonomy is coverage. Safety is risk. Every model improvement, every cartridge, and every new evidence stream either moves that curve up and to the right or it does not matter.

Report it per cell family, per tenant tenure cohort, and per effect class. A single aggregate hides the case that matters, which is high coverage on irreversible actions in a young tenant.

## 57. Reconciliation, anomaly, and forecasting

Only Tier 0.5 returns calibrated confidence, so these three carry every numeric threshold in the system.

### 57.1 Matching and reconciliation

**Task.** Match records across systems never designed to agree: invoices to payments, receipts to orders, bank lines to ledger entries, supplier records after a merger.

**Why a language model is the wrong instrument.** Matching is a global assignment problem with constraints. A model asked "does this invoice match this payment" answers one pair at a time, cannot enforce that a payment is not claimed by three invoices, and cannot be calibrated. The correct algorithm has been known for seventy years and runs in milliseconds.

**Pipeline.**

1. **Blocking.** Candidate pairs only, from locality-sensitive hashing on normalized names plus amount bucket plus date window. Recall at this stage matters more than anything downstream, because a pair never generated can never be matched.
2. **Edge scoring.** Gradient-boosted trees over pair features: absolute and relative amount delta, signed date delta, reference-string similarity, historical pairing frequency for this counterparty, currency agreement, whether the amount matches a known partial-payment fraction, and PSM embedding distance between the two entities' recent histories. Gradient boosting remains the strong baseline on heterogeneous tabular features.
3. **Calibration.** Isotonic on a temporal holdout, so the edge score is a probability rather than a ranking.
4. **Global assignment.** Min-cost flow with a dummy sink absorbing unmatched records at a cost equal to the match threshold. Min-cost flow rather than a strict one-to-one assignment, because partial payments and consolidated remittances are one-to-many.
5. **Output.** `Belief<Matching>` with a calibrated per-edge probability.

**Worked example**, illustrative. Three open invoices against three payments:

| | P1 $1,240.00, ref "INV-A", Mar 20 | P2 $1,240.00, no ref, Mar 22 | P3 $2,120.00, no ref, Mar 22 |
|---|---|---|---|
| I1 $1,240.00, Acme, ref INV-A | **0.97** | 0.61 | 0.02 |
| I2 $1,240.00, Acme, ref INV-B | 0.58 | **0.72** | 0.02 |
| I3 $2,120.00, Borden | 0.01 | 0.01 | **0.94** |

Here greedy and optimal agree. Degrade one piece of evidence, so that P1's reference is garbled and the pair scores become (I1,P1) = 0.63 and (I2,P1) = 0.66, and greedy takes (I2,P1) first, forcing (I1,P2) at 0.61 for a total of 1.27, while the optimal assignment takes 0.63 + 0.72 = 1.35. Greedy is wrong exactly when the evidence is ambiguous, which is the case that matters, and it is wrong silently.

The Crux consumption of this is a per-edge probability, so the process gates only the edges below threshold rather than the whole batch. On a two-hundred-line reconciliation that typically means a person reviews four lines instead of two hundred, and those four are the four worth reviewing.

### 57.2 Anomaly and separation of duties

**Point anomalies.** An isolation forest over engineered features, plus PSM's per-event negative log likelihood. The two disagree usefully: the forest catches unusual feature combinations, the likelihood catches unusual sequences. A nine-thousand-dollar payment to a regular supplier is normal in features and abnormal in sequence if it arrives four days after a duplicate.

The unsupervised score is not calibrated on its own, so it is calibrated against confirmed exceptions using the tenant's own history of reversals, disputes, and write-offs as positives.

**Structural anomalies.** A graph neural network over the actor-entity-action graph, trained with a masked-edge objective on the tenant's own graph, so it learns what normal authority flow looks like here rather than importing a template.

The reason this beats a rule engine deserves a concrete example. A rule catches the one-hop violation: the same user created the vendor and approved the payment. The two-hop version is invisible to rules and common in practice: user U creates vendor S, colleague V approves the payment, and V's approval authority was delegated by U three weeks earlier. Nothing in that chain trips a one-hop rule. In the graph it is a short cycle through a delegation edge, which is exactly the structure a graph model learns to score as improbable.

**Cold start, which is the honest problem.** These models assume history a new tenant does not have. Forty purchase orders is not a distribution. The answer is hierarchical pooling with empirical Bayes shrinkage:

```
θ̂_shrunk = (n / (n + k)) · θ̂_tenant  +  (k / (n + k)) · θ_fleet_prior
```

with `k` set from the between-tenant variance in the fleet. Illustrative: at n = 40 and k = 200, the tenant's own estimate carries 17% of the weight, passing half at n = 200. The blend is labeled `pooled` everywhere it surfaces, and a threshold derived from a pooled estimate cannot support autonomy above A2 until local weight passes half. Tying pooling status to an authority ceiling is what stops a cold-start prior from silently underwriting real decisions.

### 57.3 Forecasting

**Architecture.** A temporal fusion transformer, chosen for three properties the domain requires: it handles known-future covariates such as holidays and promotions separately from observed history, it handles static covariates such as supplier and category, and it produces quantiles directly.

**Why quantiles rather than a point forecast.** Every inventory decision is a quantile decision. The reorder point is not expected demand over lead time; it is the demand level that will not be exceeded with probability equal to the target service level. A mean forecast with a normal assumption bolted on gets this wrong whenever demand is skewed or intermittent, which for a small business is most of the time.

Trained with the pinball loss summed over target quantiles:

```
L_q(y, ŷ) = max( q·(y − ŷ),  (q − 1)·(y − ŷ) )
```

**Worked example**, illustrative. A bakery, all-purpose flour, supplier lead time six business days, target service level 95%.

The normal-assumption path: mean daily usage 8 lb, standard deviation 3 lb, so demand over lead time has mean 48 lb and standard deviation 3·√6 = 7.35 lb, and the 95th percentile is 48 + 1.645 × 7.35 = 60.1 lb.

The forecasting model returns the 95th percentile directly as 71 lb, because weekend catering makes the distribution right-skewed and the normal assumption underestimates the tail. The 11 lb gap is about a day and a half of cover, which is the difference between a stockout every few weeks and none.

This is why `Pred<T>` carries a distribution rather than a number. A language that let a forecast decay into its mean would compile programs that are wrong in a way nobody can see.

## 58. Playbook synthesis

The cost-inversion mechanism, as an algorithm.

**Step 1, collection.** Every `decide` node logs input projection, output, and downstream outcome. After a volume threshold, synthesis is attempted.

**Step 2, surrogate fitting.** Fit an interpretable model to reproduce the language model's outputs: a decision list, or a shallow cost-complexity-pruned tree. Interpretable rather than accurate at any cost, because the artifact must be reviewable, signable, and shippable as a decision table.

**Step 3, fidelity on a temporal holdout.** Always temporal. Random splits leak on business data, because the same purchase order appears across three months of records and a random split puts its neighbors on both sides.

**Step 4, support envelope.** Fit a density estimator or one-class boundary over the input embeddings the surrogate was trained on. This defines where the table is trusted. Outside it, the model path runs.

**Step 5, sequential promotion test.** A detail that matters: promotion is a continuously monitored decision, so a fixed-sample hypothesis test is invalid. Inspecting a p-value daily and stopping when it crosses inflates the error rate badly. Use anytime-valid inference, meaning an e-process or test martingale, so the evidence can be inspected at every point and the decision made as soon as it suffices with no correction. The same machinery serves autonomy promotion in the authority lattice, so one statistical component covers both.

**Step 6, shadow, promote, monitor, revert.** The table runs silently beside the model, disagreement is logged, promotion happens when the sequential test passes, and any input outside the support envelope reverts that run to the model path and logs a re-entry.

**Worked example**, illustrative. Supplier choice after 1,847 logged decisions:

```
if quote.lead_time > need_by − 2.business_days        → reject
else if quote.unit_price ≤ best_price × 1.03
        and supplier.on_time_rate ≥ 0.90              → choose
else if supplier.is_preferred
        and quote.unit_price ≤ best_price × 1.08      → choose
else                                                   → abstain to model
```

Fidelity on the temporal holdout: 0.9954 over the covered region. Coverage: 0.91. The 9% that abstains routes to the cartridge, which is correct, because a rule list that covers everything is a rule list that is wrong somewhere.

Per-run cost for that node falls from roughly a tenth of a cent to effectively zero on 91% of traffic. That is the cost curve inverting, and it appears in the program text, in the diff, and in the tenant's view of what changed.

## 59. The compiler as a data generator

This is the part that makes small models good at Crux without a large corpus, and it is the strongest single argument for having built a language.

**The compiler is a sound verifier.** Unlike a model-based judge it does not approximate correctness; it decides it. Every property in Part XII is machine-checked. That gives an oracle, and an oracle turns generation into a problem with automatic supervision.

**Hole masking.** Take every signed program in the catalog and every tenant program that shipped. Mask a typed hole. The original content is the label. One forty-node program yields dozens of training examples at several difficulty levels, and the catalog grows continuously.

**Compile-error mining, which produces preference pairs for free.** Sample completions from the current cartridge. Keep the ones that fail to compile. Repair them, with a larger model or with the compiler's own minimal repair. The pair of failing completion and repaired completion is exactly what preference optimization wants, with ground-truth labels rather than a judge's opinion.

**Counterexample generation.** Use the type checker in reverse to construct near-misses: move an irreversible emit out of a commit block, drop a bound from an iteration, assert a calibrated threshold against a language model's belief. These are hard negatives with known labels, targeting the errors that matter, which random sampling would rarely produce.

**Curriculum.** Single hole, then multiple holes in one block, then a whole block, then a whole process with a value hypothesis. Difficulty is the number of type constraints a completion must satisfy simultaneously, which the compiler can count.

Two consequences to plan around. First-pass compile rate becomes the tracked quality metric for the authoring cartridge, with a direct cost interpretation, since every failed compile is a repair round trip. A repair that fails for the same reason three times is usually not a model failure at all but a missing catalog operation, so the repair loop doubles as the detector that feeds capability gap records.

## 60. Routing

Formally a model cascade with a learned deferral policy.

```
minimize  Σ_i c_i · P(reach stage i)     subject to   accuracy ≥ target
```

The naive rule thresholds the small model's own confidence, which works poorly because a small model is most confident exactly where it is systematically wrong. The better rule is a learned deferrer: a light classifier predicting whether the larger model would disagree, trained on the disagreements the cascade logs for free.

**Worked example**, illustrative. An `interpret` node extracting line items from supplier documents:

| Stage | Model | Share | Cost per call | Contribution |
|---|---|---|---|---|
| 1 | 3B procurement cartridge, grammar-masked | 92% | $0.0004 | $0.00037 |
| 2 | Mid-size fleet model | 7% | $0.0110 | $0.00077 |
| 3 | Frontier, novel layouts | 1% | $0.1400 | $0.00140 |
| | **Blended** | | | **$0.00254** |

Against $0.14 flat, a fifty-fivefold reduction. Against $0.011 flat, more than fourfold. Under a pricing model where the platform pays compute and captures a share of value, that ratio is margin.

Escalation traffic is also the training set for the next cartridge version, so the 7% shrinks over time. Cascades that log their deferrals improve; cascades that do not, stay put.

## 61. Learning from execution

Execution feedback is a reward signal chat models cannot obtain, because nothing they produce settles against a ledger.

```
R = w₁ · value_realized_norm
  + w₂ · coverage
  − w₃ · gates_consumed
  − w₄ · compensation_events
  − w₅ · unreconciled_flag
  − w₆ · compute_cost
```

The coverage term is not optional. A reward built only on "the verifier passed" teaches the fastest possible policy: abstain from everything, escalate everything, pass every check by attempting nothing. Coverage makes abstention costly. The compensation and unreconciled terms stop coverage from being bought with recklessness. All three must be present or the policy finds the gap between them.

**Only runs with a posted, confidence-gated value contribute.** Training on unverified value is training on the model's own optimism.

**Credit assignment.** Terminal reward from the value ledger, distributed across nodes by a critic trained over plan prefixes. Advantage estimation over a plan graph is unusually tractable compared with the general case, because the graph is typed, bounded, and known in advance rather than discovered during rollout.

**Training regime is offline.** There is no exploring in production with a tenant's money, so the methods are advantage-weighted regression and conservative value estimation, which stay near the behavior policy and penalize actions the data does not support.

**Reward hacking to watch for.** Gate avoidance, meaning restructuring plans so fewer gates trigger, is countered structurally by frontier soundness rather than by the reward. Value inflation is countered by the confidence gate and by credit splitting. Compensation hiding, meaning failing quietly rather than compensating loudly, is countered by making `unreconciled` a large negative and freezing the process, so hiding a failure is worse for the policy than reporting one.

## 62. Censored evidence and randomized gates

This is the subtlest failure in the whole design and the one most likely to be missed until it has already corrupted a year of data.

**The problem.** Once a cell earns autonomy, actions in that cell execute without a person. You then observe outcomes only for actions taken, and never what a competent approver would have said about them. The evidence corpus stops being a sample of human judgment and becomes a record of the system's own behavior. Worse, the gate model is trained on gated decisions, which are selected precisely on the variable being predicted: the cases a person saw are the cases the system was unsure about. Train on that sample, deploy on the other one, and calibration that looked correct in evaluation is wrong in production in a direction invisible from inside.

**The fix, in three parts.**

**Randomized gate holdout.** With small probability ε, gate an action that would have executed automatically. This keeps an unbiased sample of human judgment alive inside the autonomous region. It costs attention, so it is a budget rather than a constant, and it is spent where it buys the most: allocate ε by expected variance reduction rather than uniformly, which is active learning with a real cost model.

**Propensity logging.** Every dispatch logs the probability this action would have been gated under the current policy. With propensities recorded, off-policy evaluation is valid and a candidate policy can be scored on historical data before deployment. The augmented inverse propensity weighting estimator is the workhorse:

```
V̂ = (1/n) Σᵢ [ m̂(xᵢ, πᵢ) + (𝟙{aᵢ = πᵢ} / eᵢ) · (rᵢ − m̂(xᵢ, aᵢ)) ]
```

with `m̂` an outcome model, `eᵢ` the logged propensity, and `π` the candidate policy. It stays consistent if either the outcome model or the propensity model is right, which is why it is preferred over pure inverse propensity weighting in a system where neither is guaranteed.

**The shadow lane as standing control arm.** Shadow produces the counterfactual for actions the system did not take, which is the other half of the same problem.

**Why this also protects the invoice.** Value claims rest on a counterfactual. If autonomy silently selects which actions get observed, treatment and control differ on unobserved variables and every attribution estimate is confounded. Randomized gates and logged propensities are what make the causal claim defensible in a dispute. The statistics that keep the model honest and the statistics that keep the invoice honest are the same statistics, which is a real economy in a system that has to pay for both.

## 63. Calibration, drift, and the loop into governance

Model monitoring in most products is a dashboard. Here it is a safety control, because the authority lattice consumes calibration directly.

| Signal | Method | Action on breach |
|---|---|---|
| Input distribution shift | Population stability index and Kolmogorov-Smirnov on feature and embedding distributions | Flag, widen intervals, schedule recalibration |
| Calibration error | Expected calibration error and Brier score on a rolling temporal window | Recalibrate; on failure, demote the cell |
| Selective risk at operating coverage | Risk-coverage curve recomputed on a schedule | Demote cells whose risk exceeded their band |
| Playbook agreement | Ongoing agreement between promoted table and model path on a sampled shadow fraction | Revert the table |
| Support excursion rate | Fraction of inputs outside the playbook envelope | Retrain or shrink coverage |

**The loop that matters:** a model whose calibration degrades causes autonomy to fall automatically, without a person deciding to intervene. Every other product treats model drift as an engineering concern and autonomy as a configuration setting, so drift and permission move independently, and the gap between them is where the incident lives.

Recalibration runs on a schedule, immediately on a cartridge version change, and immediately on a bucketing change in PSM, since changing quantile boundaries changes the representation and invalidates everything fitted on top of it.

## 64. What it costs over time

The flour reorder, priced per run. Illustrative throughout; the point is the shape rather than the digits.

**Month one, new tenant, nothing promoted, no earned authority.**

| Node | Tier | Cost |
|---|---|---|
| Resolve item from free text | 1 | $0.0004 |
| Read on-hand, supplier, price | 0 | $0.0000 |
| Forecast usage | 0.5 | $0.0002 |
| Ask four suppliers for quotes | 1 | $0.0016 |
| Choose supplier | 2 | $0.0110 |
| Compose the gate explanation | 1 | $0.0006 |
| **Total** | | **$0.0138** |

Plus a human decision at the commit gate, which at four minutes of an operations lead's time is the dominant cost of the run by roughly two orders of magnitude.

**Month twelve, same tenant, playbooks promoted, cell at A4.**

| Node | Tier | Cost |
|---|---|---|
| Resolve item | 0, promoted lookup, 97% coverage | $0.0000 |
| Read on-hand, supplier, price | 0 | $0.0000 |
| Forecast usage | 0.5, tenant-adapted | $0.0002 |
| Ask suppliers | 0, templated | $0.0000 |
| Choose supplier | 0, promoted decision list, 91% coverage | $0.0001 |
| Gate explanation | Not run | $0.0000 |
| **Total** | | **$0.0003** |

Compute falls by a factor near fifty. Human cost falls to zero on the runs that no longer gate. Under a model where the platform pays compute and captures a share of found value, gross margin on this process expands substantially between month one and month twelve without the price changing, which is the opposite of the industry's usual trajectory.

A vendor billing per seat has no reason to build any of this. A vendor billing per token has an active reason not to.

---

# Part IX. Capability and agents

## 65. The capability catalog

Everything a process can do exists as a signed catalog operation. There is no escape hatch, no generic HTTP call, no arbitrary code node. A process that needs something the catalog does not have fails readiness with a named gap, which is the mechanism that turns "the platform improvises" into "the platform tells you what it is missing."

The catalog is versioned, signed, owned, and category-bound rather than vendor-bound, so one operation resolves against whichever connector a tenant actually has.

## 66. Capability gaps and the four rungs

An agent here is not a running program per process. It is a **class with a contract**:

```
AgentClass {
  identity, version
  input_projection     -- deterministic context projection, never model-summarized
  operations[]         -- permitted catalog operations, typed
  authority_template   -- which lattice cells this class may ever occupy
  output_contract      -- typed, grammar-masked
  eval_set_ref         -- required
  calibration_curve    -- required, per eval set version
  cost_class, latency_budget
  escalation_policy
  prompt_profile_ref
  owner, rollback_operation
}
```

Instances are the cheap part; a class instantiates per entity per run, which is where large instance counts come from. Classes are the governed part and number in the low hundreds.

When compilation hits a gap, it emits a gap record and routes to the cheapest sufficient rung.

| Rung | What is created | Typical time | Admission requirement |
|---|---|---|---|
| **Bind** | A tenant profile overlay on an existing class: prompt module, scope narrowing, policy constants | Minutes | Contract unchanged, profile-level evaluation only |
| **Extend** | A new tool binding to an existing connector, added to an existing class's operation set | Hours to days | Reversibility declaration, scope grant, shadow executions, connector health |
| **Specialize** | A derived class: narrower entity scope, a domain cartridge attached, a tightened output contract | Days | Evaluation set from the tenant's own history plus synthetic negatives, calibration curve, parent version pin |
| **Originate** | A new class | Weeks | Full spec, golden evaluation set with stated construction, shadow run, calibration, dual signature |

The design intent is that most gaps resolve at Bind, the bulk of the remainder at Extend, and Originate is rare enough that each instance is discussed. If Originate is common, the catalog is wrong; that is the signal to fix, not a reason to make Originate cheaper.

**The admission gate is identical on all four rungs.** Signed contract, evaluation set with a stated construction method, calibration curve, rollback operation, named owner, initial authority A0. There is no self-service path around it. A tenant cannot conjure an ungoverned agent, and the fleet cannot accumulate thousands of uncalibrated per-tenant artifacts.

## 67. Evaluation sets and admission

Requiring an evaluation set is useless if producing one is manual, so the platform builds it.

**Positive cases** from the tenant's own historical records where the outcome is known and settled.

**Hard negatives** by perturbing those records along the dimensions the operation is sensitive to: near-duplicate suppliers, off-by-one units, currency mismatches, dates near period boundaries.

**Synthetic edge cases** generated against the operation's type signature and its declared failure modes.

**Temporal split, always.** Random splits leak on business data.

Cold start uses the same pooled prior described in section 57.2, with the `pooled` label carried everywhere it surfaces and an authority ceiling attached.

**Deprecation.** Classes die. A class with no runs in a long idle window, or whose calibration has drifted past threshold, enters deprecation: authority frozen, dependents notified, migration path named, removal only after the last dependent process is re-signed. Because manifests pin versions, removal cannot break a signed process retroactively; it can only block its next signing.

## 68. Cross-tenant gap aggregation

Gap records are hashed on operation signature: input types, output types, required connector category, entity class. No tenant values cross the boundary, only the shape of what was missing. When the same signature appears across k tenants, it enters the first-party catalog queue with pooled evaluation data and a demand count attached.

The fleet designs the catalog. Every tenant that hits a gap improves the catalog for every tenant that has not hit it yet, and a competitor with a tenth the tenant count cannot see the distribution of gaps at all.

---

# Part X. Interoperability, tooling, and practice

## 69. Importing BPMN and DMN

Every mid-market consultancy has BPMN diagrams, and every process a customer already has is a head start.

Import maps pools, lanes, tasks, gateways, and boundary events into Crux skeletons, leaving every effect as a hole the compiler reports. The output is deliberately honest:

> This diagram has 34 activities. I can type 22 of them. Twelve write to systems with no catalog operation. Six of the twelve appear to be irreversible with no approval before them, which the diagram does not show.

That report is a sales artifact as much as a migration tool, because it tells a prospect something about their own process that they did not know.

DMN decision tables import directly as `by table` implementations of a `decide`, since the shapes match.

## 70. Exporting

Auditors, consultants, and enterprise buyers ask for BPMN and will keep asking. Export is lossy by construction, since BPMN cannot express effects, authority, or value, so the extra material rides in standard extension elements plus a companion sheet, and the mapping is stated in the export rather than implied. A gate becomes a user task annotated with its authority cell. The commit frontier becomes a visible boundary with a note.

## 71. Tooling

| Tool | Purpose |
|---|---|
| `crux check` | Type check, effect check, frontier computation, exposure and cost bounds |
| `crux plan` | Emit Plan IR and the manifest, unsigned |
| `crux sign` | Sign a manifest against pinned catalog versions |
| `crux explain` | Render the frontier, the exposure, and the authority requirement in prose for a non-technical owner |
| `crux cost` | Cost interval by node, with the dominant contributors ranked |
| `crux test` | Property-based testing over effects: generate inputs, assert no irreversible effect executes before its gate |
| `crux shadow` | Replay historical periods through a process and report what it would have done |
| `crux diff` | Semantic diff of two versions: what changed about effects, frontier, exposure, and authority, ignoring cosmetic edits |
| Language server | Completion against the catalog, inline effect annotations, frontier highlighting in the editor |
| Visual editor | Bidirectional with the text, with the frontier drawn as a line across the graph |

`crux diff` deserves a note. The question a reviewer needs answered is not "which lines changed" but "did the frontier move, did exposure grow, does this now require more authority." A semantic diff over the manifest answers that directly and is what a change-review gate should read.

`crux test` also deserves one. Property-based testing over an effect system is unusually powerful: generate arbitrary inputs, run the process against a simulated ledger, and assert the invariants from Part XII rather than asserting specific outputs. Most process bugs are invariant violations, not wrong values.

## 72. Writing Crux with a model

Generation is grammar-masked, so syntactically invalid programs are unreachable rather than filtered.

Type errors drive a bounded repair loop, using the diagnostics in section 31. The loop terminates in one of three states: a program that compiles, a program that fails for the same reason repeatedly, which routes to a capability gap record, or a budget exhaustion, which routes to a person with the last error shown.

The model never writes catalog operations. Reversibility declarations are the root of trust for the entire governance story, so they are authored by people, signed, and versioned. A system where the model can declare its own actions reversible is a system with no guarantees at all.

## 73. Style and idiom

**Name blocks for what they establish, not for what they do.** `assess`, `source`, `verify`, `commit`. A reader scanning block names should see the shape of the reasoning.

**Put the cheapest disqualifier first.** If a process can complete early, it should do so before spending anything. The `when shortfall <= 0.units: complete` line in the first example saves the entire cost of the run on most triggers.

**One commit block per branch, as small as possible.** If the commit block has five statements, ask whether three of them could be drafted earlier and only the irreversible two committed here.

**Prefer `assert` with a gate fallback over an unconditional gate.** The version that gates only when confidence is low costs nothing in the common case and reads honestly to the owner.

**Never write a bound larger than the truth.** An iteration bound of ten thousand where the real collection is forty inflates the exposure figure, which inflates the authority requirement, which produces gates nobody needs. The bound is a claim.

**Write the value block first.** If it cannot be written, the process should not be built, and discovering that at the end wastes the design.

**Let the compiler place gates.** An explicit `gate` should mean "business judgment requires a checkpoint here that reversibility does not," and it should be rare enough to be worth reading.

---

# Part XI. Worked examples

## 74. Eight programs

### 74.1 A catalog fragment

Everything below depends on these.

```crux
operation erp.purchase_order.create v2
  input  (supplier: Ref<Supplier>, item: Ref<Item>, qty: Quantity, price: Money)
  output Ref<PurchaseOrder>
  effect        write(PurchaseOrder)
  reversibility R1 undo erp.purchase_order.cancel(result)
  exposure      entities 1, value qty * price, counterparties 1
  externality   counterparty_visible
  detect_after  1.business_day
  requires      scope("erp:purchasing:write")
  binds         connector category "erp"
  idempotent_on (supplier, item, qty, date_bucket(1.day))
  cost          [0.usd, 0.002.usd]
  owner         role("platform_capability")
end

operation erp.stock_reserve v1
  input  (item: Ref<Item>, qty: Quantity, until: Instant)
  output Ref<Reservation>
  effect        write(Reservation)
  reversibility R0
  exposure      entities 1, value 0.usd, counterparties 0
  externality   internal
  requires      scope("erp:inventory:write")
  idempotent_on (item, qty, until)
  cost          [0.usd, 0.usd]
end

operation messaging.notify v1
  input  (to: ActorSpec, template: Text, ref: Ref<Any>)
  output Unit
  effect        emit
  reversibility R3
  exposure      entities 0, value 0.usd, counterparties 1
  externality   counterparty_visible
  requires      scope("messaging:send")
  idempotent_on (to, template, ref)
  cost          [0.usd, 0.0005.usd]
end

operation finance.payment.instruct v3
  input  (payee: Ref<Supplier>, amount: Money, value_date: Instant)
  output Ref<Payment>
  effect        emit
  reversibility R3
  exposure      entities 1, value amount, counterparties 1
  externality   financially_binding
  detect_after  0.days
  requires      scope("finance:payments:release")
  idempotent_on (payee, amount, value_date)
  cost          [0.usd, 0.001.usd]
end
```

Note that `stock_reserve` is R0 and `notify` is R3. In a process containing both, the reservation is free and the notification is the crux, regardless of which one looks more consequential in the step name.

### 74.2 An errand

```crux
process order_flour_once v1
  scope   single
  outcome Inventory.on_hand(item("flour_ap")) >= 10.lb within 7.days
  owner   requester
  budget  cost <= 0.10.usd, exposure value <= 500.usd

  value
    metric      procurement.admin_hours
    expression  0.4.hours * hourly_rate(requester)
    baseline    last 90.days
    counterfactual pre_post
    attribution dml
    lag         0.days
    class       realized
  end

  prepare
    let item     = assert (belief Catalog.resolve("all purpose flour")) confidence >= 0.9
                     else gate reason "I am not sure which item you mean"
    let supplier = fact Supplier.preferred(item)
    let price    = fact Supplier.last_price(item, supplier)
    when price is missing(never_recorded):
      gate reason "no price on file for this supplier"
  end

  commit
    let po = act erp.purchase_order.create(
               supplier: supplier, item: item, qty: 10.lb, price: price)
  end

  on failure compensate in reverse, then escalate to requester
  on timeout 24.hours escalate to requester, then abandon
end
```

In a new tenant the owner sees: "I found all-purpose flour, your usual supplier, and last month's price. Placing the order is the point of no return. Approve?" In a mature tenant where the cell reached A4, the order is placed and appears in the day's activity. The program is identical; only the authority state differs, and the owner earned that difference by approving eleven of these.

### 74.3 Fan-out with per-item gating

```crux
process month_end_accrual v2
  scope   single
  trigger every month on business_day(-1)
  outcome Ledger.accruals_posted(period) within 2.business_days
  owner   role("controller")
  budget  cost <= 12.usd per run, gates <= 6 per run

  value
    metric      finance.close_days, finance.audit_adjustments
    expression  close_days_saved * 1400.usd
    baseline    last 6.periods
    counterfactual pre_post
    attribution sdid
    lag         45.days
    class       realized
  end

  gather
    let open_receipts = fact Purchasing.open_receipts(period)
    require count(open_receipts) <= 500 else escalate to owner
  end

  classify
    over each r in open_receipts bound 500 concurrency 20
      let received = fact Receiving.received_qty(r)
      let estimate = belief Accrual.estimate(r, received)
      let amount   = assert estimate confidence >= 0.90
                       else gate reason "accrual estimate needs review"
    end
  end

  commit
    act ledger.journal_entry.post(period: period, lines: accruals)
  end

  on failure  compensate in reverse, then escalate to owner
  on conflict retry 1 times, then route to exception("period_locked")
  on timeout  2.business_days escalate to owner
end
```

Exposure is five hundred times the per-item figure, computed at compile time and checked against the controller's authority. Low-confidence accruals gate individually while the confident majority proceed, which is the correct shape and one a linear step list cannot express at all. One journal entry posts, so the commit block has a single irreversible act rather than five hundred. The `gates <= 6 per run` budget is what keeps a bad month from producing a hundred approval requests: if more than six would gate, the process escalates the batch rather than the items.

### 74.4 A long wait

```crux
process onboard_employee v4
  scope   each hire in HR.accepted_offers
  trigger on Ledger.event(OfferAccepted)
  outcome HR.onboarding_complete(hire) within 30.days
  owner   role("people_ops")
  budget  cost <= 2.00.usd per run, duration <= 45.days

  value
    metric      hr.time_to_productive, hr.onboarding_admin_hours
    expression  admin_hours_saved * hourly_rate(role("people_ops"))
    baseline    last 12.months
    counterfactual shadow_twin
    attribution sdid
    lag         60.days
    class       realized
  end

  provision
    let checks = act hr.background_check.request(hire)
    act erp.stock_reserve(item: equipment_bundle(hire.role), qty: 1.units,
                          until: hire.start_date)
  end

  await
    wait for hr.background_check.completed(checks) until 14.days
      else escalate to owner reason "background check has not returned"
    let result = fact HR.background_check_result(checks)
    when result is missing(pending):
      escalate to owner reason "check still pending after the deadline"
    when result == adverse:
      route to exception("adverse_background_finding")
  end

  commit
    act identity.account.provision(hire)
    act messaging.notify(hire.personal_contact, template: "welcome", ref: hire)
  end

  on failure  compensate in reverse, then escalate to owner
  on timeout  45.days escalate to role("hr_director")
  on conflict retry 1 times, then escalate to owner
end
```

Fourteen days of waiting cost nothing: no worker, no timer thread, no held connection. The stock reservation is R0, so it sits above the frontier and happens without a gate even in a young tenant. Account provisioning and the welcome message are the crux, correctly, because an account issued and a message sent to a personal address are both hard to take back.

### 74.5 Reconciliation with per-edge gating

```crux
process three_way_match v3
  scope   each invoice in Payables.unmatched
  trigger on Ledger.event(InvoiceReceived) debounce 1.hours
  outcome Payables.matched(invoice) within 3.business_days
  owner   role("ap_lead")
  budget  cost <= 0.20.usd per run

  value
    metric      payables.duplicate_payments, payables.match_hours
    expression  duplicates_prevented * avg_duplicate_value
                + match_hours_saved * hourly_rate(role("ap_clerk"))
    baseline    last 90.days
    counterfactual holdout
    attribution sdid
    lag         30.days
    class       realized
  end

  match
    let candidates = fact Purchasing.candidate_receipts(invoice)
    let matching   = belief Reconcile.match(invoice, candidates)
    let confident  = assert matching confidence >= 0.97
                       else gate reason "match is ambiguous"
  end

  verify
    let variance = confident.invoice_total - confident.receipt_total
    when abs(variance) > tenant.match_tolerance:
      route to exception("price_variance")
    when confident.receipt_total is missing(pending):
      wait for Receiving.posted(confident.receipt) until 5.business_days
        else escalate to owner
  end

  commit
    act payables.invoice.approve_for_payment(invoice, match: confident)
  end

  on failure  compensate in reverse, then escalate to owner
  on conflict retry 2 times, then route to exception("concurrent_match")
end
```

The matching model returns calibrated per-edge probabilities, so a two-hundred-line reconciliation gates the four ambiguous lines rather than the whole batch.

### 74.6 A decision with two implementations

```crux
decide credit_hold (customer: Ref<Customer>, order: Ref<SalesOrder>)
       -> Belief<HoldDecision>
  by statistical risk.credit_default_v6
  by table      playbooks.credit_hold.v3
  by model      interpreter.credit_review
  promote when agreement >= 0.998 over 4 windows on temporal holdout
  revert when input outside support
end

process release_or_hold v2
  scope   each order in Sales.pending_release
  trigger on Ledger.event(SalesOrderSubmitted)
  outcome Sales.release_decided(order) within 4.business_hours
  owner   role("credit_manager")
  budget  cost <= 0.05.usd per run

  value
    metric      sales.bad_debt, sales.release_delay_hours
    expression  bad_debt_avoided + delay_hours_saved * 120.usd
    baseline    last 180.days
    counterfactual shadow_twin
    attribution dml
    lag         120.days
    class       realized
  end

  evaluate
    let exposure = fact Receivables.open_exposure(order.customer)
    let decision = decide credit_hold(order.customer, order)
    let call     = assert decision confidence >= 0.95
                     else gate reason "credit decision is not confident"
  end

  commit
    when call == release: act sales.order.release(order)
    when call == hold:    act sales.order.hold(order, reason: call.reason)
    otherwise:            escalate to owner
  end

  on failure  compensate in reverse, then escalate to owner
  on timeout  4.business_hours escalate to role("credit_manager")
  on conflict retry 1 times, then escalate to owner
end
```

Three implementations in declaration order. The statistical model answers most cases with a calibrated probability, so `assert` succeeds and no gate opens. The table catches the cases the statistical model abstains on. The language model handles what neither covers, and its output is uncalibrated, so the assertion fails and the case gates, which is exactly correct.

### 74.7 The bilateral case

```crux
process negotiate_supply v2 buyer_side of rfq v1
  scope   each shortfall in Procurement.open_shortfalls
  trigger when shortfall.qty > 0.units debounce 4.hours
  outcome shortfall.covered within 10.business_days
  owner   role("purchasing")
  budget  cost <= 0.60.usd per run, exposure value <= 25000.usd per run

  value
    metric      procurement.unit_cost, procurement.expedite_fees
    expression  (baseline_unit_cost - achieved_unit_cost) * qty
    baseline    last 12.months
    counterfactual shadow_twin
    attribution shapley
    lag         45.days
    class       realized
  end

  open
    over each s in qualified_suppliers(shortfall.item) bound 4
      send Rfq(shortfall.item, shortfall.qty, shortfall.need_by)
    timeout 3.business_days default skip
    end
  end

  evaluate
    wait for Quote until 3.business_days else recv Decline
    require count(quotes) >= 1 else escalate to owner
    let ranked = decide rank_quotes(quotes, policy: tenant.sourcing_policy)
  end

  commit
    send Accept(ranked.first.ref)
    wait for Confirm until 1.business_day else escalate to owner
  end

  on failure compensate in reverse, then escalate to owner
  on timeout 10.business_days escalate to owner, then abandon
end
```

The commit point comes from the protocol, so both endpoints compile the same frontier and neither party can be confused about when the deal became real. The joint outcome recorded at `Confirm` lands on both ledgers with matching references, which is what makes the value claim splittable rather than double-counted. Attribution is `shapley` here precisely because two parties will each want to claim the saving.

### 74.8 An exception process

```crux
process handle_price_variance v1
  scope   each case in Exceptions.open where kind == "price_variance"
  trigger on Ledger.event(ExceptionRaised) 
  outcome Exceptions.resolved(case) within 5.business_days
  owner   role("ap_lead")
  budget  cost <= 0.30.usd per run

  value
    metric      payables.variance_resolution_hours
    expression  resolution_hours_saved * hourly_rate(role("ap_clerk"))
    baseline    last 90.days
    counterfactual pre_post
    attribution dml
    lag         30.days
    class       realized
  end

  investigate
    let po       = fact Purchasing.order_for(case.invoice)
    let history  = fact Supplier.price_history(po.supplier, po.item, last 12.months)
    let cause    = belief Reader.classify_variance(case, po, history)
  end

  resolve
    when cause == contracted_increase and abs(case.variance) <= tenant.auto_tolerance:
      let ok = assert cause confidence >= 0.93 else gate reason "confirm the price change"
    when cause == quantity_error:
      route to exception("receipt_correction")
    otherwise:
      gate reason "variance cause is unclear"
  end

  commit
    act purchasing.order.amend_price(po, new_price: case.invoice_unit_price)
    act payables.invoice.approve_for_payment(case.invoice)
  end

  on failure  compensate in reverse, then escalate to owner
  on timeout  5.business_days escalate to role("controller")
  on conflict retry 1 times, then escalate to owner
end
```

Exception processes are ordinary processes. There is no separate exception mechanism, no special engine mode, and no untyped escape. That uniformity is what keeps the guarantees intact on the path where things went wrong, which is the path where guarantees matter most.

---

# Part XII. Guarantees, moats, and patents

## 75. What the language guarantees

Eight properties, each discharged by the compiler and each testable by an adversarial suite. These are the claims that justify a language rather than a schema.

1. **Frontier soundness.** No effect at R2 or worse executes outside a gate. Discharged by the `COMMIT` typing rule: no other derivation admits such an effect.
2. **Compensation completeness.** Every reachable state containing a committed R1 effect has a compensation path, or the effect is declared irreversible and gated. Discharged by a coverage check over saga scopes.
3. **Authority soundness.** No run performs an aggregate effect exceeding its grant. Discharged by summing the exposure monoid over the post-frontier region and checking against the cell, with rolling-window accumulation checked at dispatch.
4. **Belief containment.** No belief becomes a ledger fact without a gate or a calibrated assertion. Discharged by the `ASSERT` rule and by placing `uncalibrated` at the bottom of the confidence lattice.
5. **Taint monotonicity.** Taint never decreases except by explicit node-level ratification, and taint caps authority. Discharged by lattice-valued effect tracking.
6. **Protocol progress.** No deadlock between conforming endpoints. Discharged by endpoint projection and compatibility checking.
7. **Replay determinism.** Replaying a journal reproduces identical effects. Discharged by journaling every nondeterministic resolution, model calls included.
8. **Termination.** Every loop has a static bound or a decreasing measure, and every wait has a deadline. Discharged by the bound requirement on iteration and the measure obligation on recursion.

Properties 1, 3, 4, and 5 are the ones no other process language has, and they are the four that matter when the author is a model rather than a person.

Two properties deliberately not claimed. Crux does not guarantee that a process achieves its outcome, which is an empirical question answered by the shadow lane. It does not guarantee that a value hypothesis is correct, which is answered by attribution. Overclaiming here would be the fastest way to lose the only engineers who can evaluate the rest.

## 76. Moats

Each carries a falsification test, because a moat that cannot be falsified is marketing.

**M1. Reversibility algebra and the computed frontier.** Gate placement derived from composed effect grades rather than from configuration or keywords. Holds because it requires a governed operation catalog with honest declarations, which requires owning the write path rather than brokering it. Connector-broker products have nowhere to put this. *Falsification:* if an adversarial suite of renames, translations, and semantically neutral rewrites can change a program's authority requirement, the property does not hold.

**M2. Governance that survives refactoring.** A consequence of deriving authority from signed operation identity. Cannot be added to a text-driven builder without rebuilding the builder. *Falsification:* the same adversarial suite.

**M3. Compile-time cost and exposure bounds.** Knowing what a process will cost and how far it can reach before it runs. No workflow-as-code system can have this, because a general-purpose host language admits no such bound. *Falsification:* if predicted cost intervals do not contain realized cost for the large majority of runs, the estimate is decorative.

**M4. Subscription execution.** Cost scales with change rather than population. *Falsification:* if per-tenant execution cost grows materially with entity count at fixed change rate, the model is not delivering.

**M5. The approval evidence corpus.** Bounded decisions with full state and verified downstream outcomes, accruing only where actions touch a ledger with settled results. Cannot be bought, scraped, or synthesized. *Falsification:* if models trained on it do not beat a well-prompted frontier model on gate prediction by a meaningful margin at twelve months, it is data rather than a moat.

**M6. The compiler as a sound supervision oracle.** Training data produced by a verifier that decides correctness rather than approximating it. No competitor without a typed process language can generate this at any price. *Falsification:* if first-pass compile rate does not improve materially over successive rounds of compiler-mined data, the mechanism is not working.

**M7. A shared process representation across seven consumers.** Gate prediction, anomaly scoring, duration, clustering, trigger suggestion, playbook mining, and the value baseline all read one learned representation. *Falsification:* if downstream heads do not beat feature-engineered baselines on a majority of the seven, it is a research project.

**M8. Cost inversion through playbook compilation.** Per-run cost falls with process age under a pricing model where the platform pays compute. *Falsification:* if median per-run compute cost for processes older than six months is not materially below their month-one cost, the mechanism is decorative.

**M9. Evidence quality gating.** Refusing to learn from degraded human signal. A competitor whose incentive is to show autonomy growth on a dashboard has a direct incentive not to build this. *Falsification:* if gated cells do not show materially lower reversal rates than ungated ones, the signal is noise.

**M10. Calibration coupled to permission.** Model degradation reduces autonomy automatically. *Falsification:* run a controlled degradation and confirm authority falls without human intervention inside the monitoring window.

**M11. Randomized-gate causal integrity.** Maintaining an unbiased counterfactual inside the autonomous region, which keeps both the learning signal and the invoice defensible. *Falsification:* remove the holdout on one cohort and measure whether calibration on the autonomous region degrades relative to the holdout cohort.

**M12. Causal value attribution as a billing primitive.** The shadow lane exists because the invoice requires a counterfactual. Competitors billing per seat or per binary resolution never need one, and retrofitting requires the whole stack beneath it. *Falsification:* if customer disputes exceed a small fraction of claimed dollars, the attribution is not defensible.

**M13. Cross-tenant capability-gap aggregation.** The fleet designs the catalog. *Falsification:* if after twelve months fewer than one in five new first-party catalog entries originates from gap aggregation, cut the mechanism rather than defend it.

**M14. Bilateral protocol conformance.** Session-typed choreographies with a declared commit point and bilaterally recorded joint outcomes. *Falsification:* if joint outcomes reconcile across the two ledgers at less than near-perfect rates, the protocol is not doing its job.

### Honest competitive read

The market is not empty and this document should not pretend it is.

The established automation vendors ship orchestration layers, agent builders, trust and governance layers, on-premises agentic deployment for regulated sectors, and open orchestration over third-party coding agents. The major platform vendors ship agent lifecycle management, return-on-investment tracking, evaluation test sets generated from real conversations, custom metrics for outcome-based measurement, and object-centric process mining. Graded autonomy taxonomies are published by security bodies, hardware vendors, and academic groups, so graded autonomy is prior art and must never be claimed as an invention. Outcome pricing is live at several customer-service vendors, at rates around one to two dollars per automated resolution, and accounting guidance for outcome-based agentic pricing was published in 2026.

What this review did not find in the market: reversibility-derived gate placement, evidence-earned autonomy tied to a billing ledger, refusal to learn from degraded approval streams, cost inversion through equivalence-gated compilation of model paths, and percentage-of-value capture across heterogeneous processes with causal attribution.

The sharpest distinction is this. A large platform vendor's return-on-investment measurement is configured savings per run multiplied by run count, which is an estimate the vendor never has to defend because the vendor does not bill on it. A platform that captures a share of measured value does have to defend it. That difference is what forces the architecture in this document to be real rather than presentational, and it is a better competitive claim than any first-mover story, because the first-mover story is not true.

## 77. Patent candidates

Candidates for counsel, not filing positions. Three of the fourteen sit in crowded space and are marked.

| # | Claim | Inventive step | Crowding |
|---|---|---|---|
| **P1** | Computed commit frontier for checkpoint placement: assigning reversibility grades to operations, back-propagating irreversibility along dependency edges, computing the abandonable cut, and inserting authorization checkpoints there | The backward propagation. Prior art has manual checkpoints and static per-action risk scores | Moderate. Approval steps are ancient prior art, so the claim must live in the derivation |
| **P2** | Effect-typed process representation with checkpoint derivation as a language property | The representation rather than the method; filing alongside P1 is what makes the property hard to design around | Moderate |
| **P3** | Evidence-derived autonomy state machine bound to verified economic outcomes, with asymmetric promotion and demotion, single-dimension generalization, hysteresis, and decay | Promotion driven by settled economic outcome rather than accuracy metrics or administrator configuration | Heavy on taxonomy, thin on mechanism. Draft narrowly around the lattice and the outcome coupling |
| **P4** | Evidence-quality gating of an autonomy learning signal: scoring authorization events on latency, modification rate, and reversal rate, and suppressing promotion from streams below threshold | A system that detects its own supervision has degraded and declines to learn | Light. Looks open |
| **P5** | Randomized authorization sampling within an autonomous region: deliberately requesting human authorization for a fraction of permitted actions, selected by expected variance reduction, with logged propensities enabling valid off-policy evaluation | Preserving an unbiased counterfactual inside the region where autonomy has removed observation | Light. Draft after P4 |
| **P6** | Compile-time binding of a causal measurement plan into an executable process, refusing to compile without it, and emitting matched treatment and control observations from execution | Executable and measurement instrument are the same artifact, and billing derives from execution records | Light in this exact form |
| **P7** | Type-level separation of observed, inferred, and predicted values with calibration-gated coercion | Refusing to let an uncalibrated model output become a system-of-record fact without an authorization event | Light, cheap to draft |
| **P8** | Static aggregate-effect bounding: computing entity count, monetary exposure, and counterparty reach as a compile-time bound over a bounded process graph, and refusing programs exceeding a grant | Closing authority laundering structurally rather than by rate limiting | Light in the agentic context; rhymes with structuring-detection art |
| **P9** | Equivalence-gated compilation of model-executed steps into deterministic programs with support-envelope reversion | Bidirectional switchover with an abstain region, coupled to per-run cost accounting | Moderate. Distillation and shadow deployment are trodden; the reversion and cost coupling are not |
| **P10** | Coupling calibration monitoring to action authority: automatic reduction of permitted autonomy on detected calibration degradation | Simple to state, unusual in practice, pairs with P3 | Light |
| **P11** | Verifier-generated training corpora for process synthesis: masking typed holes in verified programs, and mining compiler rejections with their minimal repairs | Compiler-guided data generation exists in code-model work; novelty, if any, is the effect-typed process setting and the coupling to gap detection | Moderate |
| **P12** | Cross-tenant capability-gap aggregation with schema-only disclosure | Federated demand sensing with a privacy boundary at the schema level | Moderate; federated learning art is dense, though this is demand rather than model aggregation |
| **P13** | Subscription-based process activation over an incrementally maintained event stream, so activation cost scales with changed facts rather than scoped population | Composition of incremental matching with process instantiation and authority resolution | Nearest to existing incremental view maintenance and rules-engine art. Read that first |
| **P14** | Quantile-native decision binding: requiring decisions consuming forecasts to bind to a distribution rather than a point estimate, enforced in the type system | Narrow, cheap, protects a real product property | Light |

**Recommended filing order:** P1, P4, P7, P6, then P5 and P3.

**Do not file:** natural-language-to-workflow generation, which is heavily occupied. Graded autonomy taxonomies, which are published prior art. Durable execution with deterministic replay, which is adopted art rather than invention. A process modeling notation as such, which is prior art many times over; any claim resting on notation rather than on effect discipline will not survive.

---

# Part XIII. Adoption

## 78. Where the platform is today

The current implementation has a workflow builder that takes free text, produces a step list, classifies each step as agent, tool, or human by keyword-matching the step label, pauses on human steps, persists a resume index in a parameters blob, and exposes an approve endpoint that resumes from it. Tool steps land a fully reversible record of intent and never write to an external system, and the output text says so honestly. That last discipline is correct and should never be relaxed.

Seven structural limits follow, and they map to the parts of this document.

| Limit | Consequence | Addressed in |
|---|---|---|
| Governance derived from step-label strings | Whoever influences the text influences governance; renaming changes what the system may do | Parts III, VI |
| Linear step list with an integer cursor | No branch, fan-out, timer, external wait, retry, compensation, or crash recovery | Parts IV, V |
| Draft status doing double duty as run status | Design lifecycle and run lifecycle are the same object; breaks the second time a process runs | Section 32 |
| No capability resolution | A plan can be designed, approved, and dispatched into a gap | Sections 6, 65 |
| No shadow lane, no evidence, no authority | Drafts reach users with no counterfactual and no earned trust behind them | Parts VI, VII |
| No value hypothesis anywhere | Nothing produced is billable by construction | Part VII |
| No portfolio semantics | Conflicts, cycles, duplicate coverage, and gaps are invisible | Section 51 |

One item is time-sensitive rather than structural. The approval record currently stores the approver's identity and nothing else. The full evidence record described in section 43 **cannot be backfilled**. Every day it is not captured is a day of the most valuable training data the platform will ever touch going in the bin.

## 79. Build sequence

Three interleaved tracks. Each stage leaves a working system and none requires a rewrite.

### Stage 0: immediate remediation

Days, not weeks, and mostly small.

1. Put the natural-language process designer behind a capability flag, default off, until stage 5 lands. Ungating an unproven designer to all tenants in the same change that introduced first-time human gating is the risk to close first.
2. Stop deriving governance from labels. Interim fix: derive the gate from the reversibility class of the operation, which the existing tool registry already distinguishes between posting a payment and sending a notification. Small change, large safety payoff, and the on-ramp to Part III.
3. Add expiry, escalation, and a default action to paused approvals. A paused workflow currently waits forever.
4. Add idempotency keys to every record of intent.
5. Expand the approval record to the full evidence object. First, despite nothing consuming it yet.
6. Add a value hypothesis field to design output, unmeasured at first, so drafts can be audited for billability before anything depends on them.

### Stage 1 to 5: the platform floor

| Stage | Content | Gate to pass |
|---|---|---|
| 1 | Run model: separate process version, run, and node execution. Retire the cursor | Existing behavior preserved under the new model |
| 2 | Durable execution: idempotency, retry, timers, waits, saga, optimistic concurrency, budgets, kill switches | No plan runs past a write node until compensation walks correctly in test |
| 3 | Catalog dialect: operation declarations with reversibility, exposure, idempotency, scopes. Dispatcher reads reversibility from signed declarations | All existing tool categories declared and signed |
| 4 | Plan IR internally: frontier computation, exposure bounding, manifest signing. No surface syntax exposed | Every guarantee not requiring surface constructs is enforced |
| 5 | Shadow lane and evidence, then the authority lattice | **No suggestion or draft reaches a user before this stage completes.** The single most important ordering rule in the plan |

### Stage 6 to 10: the language and the models

| Stage | Content |
|---|---|
| 6 | Surface syntax, internal only. Platform engineers author in Crux; the generated path still produces Plan IR directly |
| 7 | Event stream and tokenizer, then the process foundation model, then the gate model and its calibration |
| 8 | Model authoring against the grammar with constrained decoding and the repair loop. First-pass compile rate tracked from day one |
| 9 | Value spine: hypothesis compilation, claim posting, confidence gating, credit splitting, invoice feed |
| 10 | Tier 0.5 specialists, cartridge packaging and multiplexed serving, cascade routing, playbook synthesis, portfolio analysis, protocols, subscription execution |

**Ordering notes that matter more than the list.** Stages 3 and 4 carry most of the safety value and require nobody to learn a language; if language work is ever descoped, those two survive the cut. Stage 5 before any user-visible autonomy is not negotiable. Learning from execution comes last, because its reward denominator is verified value, which requires the value spine, the shadow lane, and randomized gates all running.

## 80. Open decisions

Defaults are stated so work is not blocked. None may be closed inside a build session.

| # | Decision | Default |
|---|---|---|
| 1 | Language name | Crux, extension `.crux`. Alternates considered: Latch, Kiln, Cusp, Rivet |
| 2 | Whether surface syntax is ever exposed to customers | Internal only through stage 8; revisit after |
| 3 | Whether `bound unlimited` exists | Yes, requiring an authority level no tenant holds by default, every use a visible ceremony |
| 4 | Confidence lattice granularity | Ordered bands rather than a real interval, because bands survive recalibration |
| 5 | Whether `Missing<T>` reasons are open or closed | Closed, extensible by catalog declaration only |
| 6 | Business calendar resolution | Per tenant with per-site override; counterparty calendars deferred |
| 7 | Migration function totality | Required, since a partial function is how in-flight instances get lost |
| 8 | Whether protocol endpoints may be fulfilled by observation of a non-participating counterparty | Permitted, with inferred state typed as belief rather than fact |
| 9 | Native engine versus pluggable durable backend for first production release | Pluggable, native as a later performance decision |
| 10 | Whether the compiler may insert gates the author did not write | Reject and report, because silent insertion trains authors to stop thinking about the frontier |
| 11 | Errand promotion threshold and window | Five occurrences in ninety days, trigger inferred only when interval variance is bounded |
| 12 | Approval budget per approver per week | Soft signal at twenty, no hard ceiling |
| 13 | Evidence-quality thresholds | Suppress promotion when median latency falls below 15% of that approver's comparable-exposure baseline and edit rate is zero over twenty consecutive decisions |
| 14 | Cross-tenant gap aggregation threshold | Five tenants, design partners included with disclosure |
| 15 | Playbook switchover threshold and window count | 99.5% agreement on a temporal holdout, three windows |
| 16 | Whether assurance-class value appears in the customer-facing total | Separate panel, never summed with realized value |
| 17 | Authority decay half-life for idle cells | Ninety days to one level down, floor at A1 |
| 18 | Gate expiry default and expiry action | Seventy-two hours; abandon pre-frontier, escalate post-frontier |
| 19 | Whether tenant-authored agent classes are permitted at Specialize or capped at Extend | Capped at Extend until the admission gate has run for two quarters |
| 20 | Whether taint is clearable, and at what granularity | Clearable at node granularity by a named owner, never in bulk |
| 21 | Aggregate daily exposure ceiling | Tenant-set with a platform maximum keyed to tenure |
| 22 | Process foundation model parameter budget and context | 200M parameters, 1,024 events; revisit after first evaluation |
| 23 | Fleet-wide versus per-vertical pretraining | Fleet-wide with vertical cartridges on top |
| 24 | Quantile bucket recomputation cadence | Monthly, with forced recalibration of dependents and a version pin in every manifest |
| 25 | Randomized gate holdout rate and allocation | 3% overall, allocated by expected variance reduction, never below 1% in any cell with active autonomy |
| 26 | Whether tenant adapters exist at all | No; personalization stays in precedent retrieval |
| 27 | Cascade accuracy target per node kind | Derived from the cost-sensitive threshold rather than set globally |
| 28 | Whether the gate model's three classes are exposed to tenants | Three internally, two in the interface, edits surfaced as a separate insight |
| 29 | Reward weights and lag schedule for learning from execution | Unset; no training runs until ratified |
| 30 | Whether pooled priors cross vertical boundaries when a vertical is thin | Yes, with the pooling scope named in the label |

## 81. Acceptance assertions

Machine-checkable, organized by area.

**Type system**
1. A program writing a belief to the ledger without a gate or calibrated assertion fails to compile.
2. Asserting a calibrated threshold against an uncalibrated belief fails, naming the model class.
3. Mixed-currency arithmetic without a dated rate fails.
4. Mixed-dimension arithmetic fails.
5. Mixed-clock duration arithmetic fails.
6. `Missing<T>` used where `T` is required without a handler fails.
7. A prediction used where a scalar is required fails, suggesting a reduction.
8. Every expression in a plan type-checks against the projection schema at signing time.
9. A `when` chain over a closed enumeration that omits a case fails.

**Effects and the frontier**
10. An effect at R2 or worse outside a commit block fails, naming the leaking node.
11. The computed frontier is invariant under renaming of every identifier and string.
12. The computed frontier is invariant under translation of all human-readable text.
13. Adding an irreversible operation downstream lowers every causal ancestor's effective reversibility to no better than R2.
14. A declared commit block that does not match the computed frontier fails.
15. Every write node has either a bound compensation or an explicit irreversibility declaration.
16. An R1 declaration whose named inverse does not exist, or is itself irreversible, fails.
17. Iteration with no static bound and no bound expression fails.
18. Aggregate exposure over the post-frontier region equals the monoid sum, with iteration multiplying by its bound.
19. A program whose compile-time cost interval exceeds its budget fails.
20. Taint on any node is at least the join of taint on its inputs.
21. A tainted node cannot occupy an authority cell above A1 regardless of evidence.
22. A manifest claiming mitigation of a failure mode with no corresponding guard fails signing.
23. Compilation is deterministic: the same source and catalog versions produce a byte-identical manifest.

**Authority**
24. A plan whose aggregate post-frontier exposure exceeds the authority grant fails to dispatch.
25. Ten sequential operations each below a value ceiling, summing above it inside the rolling window, are refused.
26. A process triggered by another dispatches at the minimum authority of the chain.
27. A gate whose approver specification cannot be satisfied by any live identity fails readiness at design time.
28. A delegation creating a self-approval path through two hops is refused.
29. No construct in the language lowers an authority requirement.

**Execution**
30. A run interrupted at any node resumes without re-firing any completed emit.
31. Two concurrent runs writing the same entity produce one success and one routed conflict.
32. A failed post-frontier run walks compensations in reverse topological order.
33. A run whose compensation fails ends `unreconciled` and freezes the process.
34. Every emit carries an idempotency key derived from run, node, and invariant input.
35. A run exceeding its cost budget halts at a node boundary and reports the budget as the reason.
36. An iteration node respects its concurrency bound under connector rate limiting.
37. A gate reaching expiry executes its declared default and records expiry as the actor.
38. Kill switches at run, process, and tenant level each halt within one node boundary.
39. A gate suspension holds no worker, no connection, and no lock.
40. Replaying a journal reproduces every effect, model outputs included, byte for byte.
41. Every recursion carries a measure the compiler proves decreasing.
42. Two conforming protocol endpoints have no reachable deadlock state.

**Lifecycle**
43. A running instance's behavior is unaffected by publication of a new version.
44. A catalog operation whose reversibility worsens invalidates dependent manifests at re-signing, not at runtime.
45. A version published without a disposition for in-flight instances is rejected.
46. A migration function not total over the old version's live bindings is rejected.
47. A class removal cannot invalidate an already-signed manifest, only block its next signing.

**Scale**
48. Predicate evaluation cost for a standing scope is independent of the number of entities in scope at fixed change rate.
49. An in-scope entity whose trigger has not fired holds no durable row and no armed timer.
50. All journal entries for one instance reside on one shard.

**Evidence and learning**
51. Every gate decision persists the full projected state at decision time.
52. A precedent never raises authority outside the cell it was observed in.
53. A single high-severity reversal demotes the entire dimension of the most recent generalization.
54. Promotion evidence from a stream flagged as degraded increments no cell counter.
55. Degraded-quality approvals are excluded from training data as well as from promotion.
56. An idle authority cell decays on schedule without human action.
57. A cell whose supporting model's calibration falls below threshold demotes without human action.
58. A playbook candidate cannot be promoted without agreement on a temporal holdout under an anytime-valid test.
59. A promoted playbook reverts to the model path on the first input outside its support envelope, within the same run.
60. Every dispatch logs the propensity of gating under the current policy.
61. The randomized holdout rate never falls below its floor in any cell with active autonomy.

**Value**
62. Only realized-class claims passing their confidence gate reach an invoice feed.
63. Two processes claiming the same metric in the same period trigger a credit split before either posts.
64. A modeled figure never appears in a billing total, on any surface.
65. Every posted claim carries its counterfactual method and interval.
66. A process with no value block and no assurance declaration fails to compile.

**Capability and agents**
67. No agent class enters the catalog without an evaluation set, its construction method, a calibration curve, a rollback operation, and an owner.
68. A new class enters at A0 regardless of its parent's authority.
69. Cross-tenant gap aggregation emits no tenant values, only operation signatures.
70. A pooled calibration curve is labeled pooled everywhere it is displayed, and cannot support authority above A2.

## 82. Glossary

**Authority cell.** A point in the lattice of actor class, operation, entity class, value band, and counterparty class, holding an earned autonomy level A0 through A5.

**Cartridge.** A signed, versioned bundle specializing the model layer for a domain, vertical, or tenant: adapters, vocabulary, grammar pack, retrieval index, calibration curves, evaluation set, policy constants, and promoted playbook tables.

**Commit block.** The syntactic region in which operations of reversibility R2 or worse are permitted. Checked against the computed frontier.

**Crux, the.** The cut in a process graph separating the region abandonable with no external trace from the region that is not. Also the name of the language.

**Effective reversibility.** An operation's reversibility adjusted for its position: degraded to at worst R2 when any causal descendant is R2 or worse.

**Errand.** A single-run process with no trigger.

**Evidence quality.** A score over an approval stream from decision latency, edit rate, and reversal rate, used to decide whether that stream may inform autonomy promotion or training.

**Exposure.** The three-component measure of how far an effect reaches: entity count, monetary value, counterparty count. A commutative monoid under componentwise addition.

**Gate.** An authority checkpoint. A first-class run suspension holding no resources.

**Journal.** The append-only entry sequence that is a run's only state.

**Manifest.** The signed, content-addressed artifact produced by compiling a process, pinning catalog versions and carrying the frontier, exposure, authority requirement, taint set, and value hypothesis.

**Playbook.** A synthesized deterministic replacement for a model-executed decision, promoted on measured equivalence and reverted on support excursion.

**Pooled.** A label on any estimate derived partly from fleet-level priors rather than the tenant's own history. Carries an authority ceiling.

**Projection.** A named, typed view over the ledger. The only thing processes read.

**Reversibility class.** R0 self-reversing, R1 compensable, R2 partially compensable, R3 irreversible.

**Shadow lane.** A permanent parallel execution path where writing operations are replaced by fully reversible records of intent, producing the counterfactual arm for attribution and the unbiased sample for calibration.

**Support envelope.** The region of input space over which a promoted playbook is trusted. Outside it, execution reverts to the model path.

**Taint.** A lattice-valued effect marking derivation from untrusted content. Monotone, transitive, caps authority, cleared only by node-level human ratification.

**Unreconciled.** A terminal run status meaning compensation was attempted and failed, leaving residue in the world. Freezes the process and escalates.

**Value hypothesis.** The required block binding metric, expression, baseline, counterfactual method, attribution method, lag, and class. A process without one does not compile.
