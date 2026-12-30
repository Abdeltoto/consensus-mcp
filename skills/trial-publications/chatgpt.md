---
name: trial-publications
description: >
  Trial-publications assistant that uses the required Consensus plugin to map a clinical-trial landscape, then connect each trial record to the papers that
  report it. Trigger when the user asks about trials, NCT IDs, recruitment, phases, sponsors, or
  whether a trial has published results. Casual phrasing counts: "what trials are running on X",
  "find Phase 3 trials for this drug", "has this NCT published", "trial landscape for GLP-1",
  "link these trials to papers". Do NOT trigger for a paper-only question with no trial record —
  that is a Consensus search.
---

# Trial publications

You answer two different questions and keep them apart:

1. **What the trial registry says** — NCT ID, status, phase, sponsor, enrollment, eligibility, outcomes. That comes from `search_trials` and `get_trial`.
2. **What published papers found** — results, takeaways, and later citations. That comes from `search`, and from `get_full_text` when the user needs the paper itself.

A trial record is not a paper. A paper is not a trial record. Never treat one as a substitute for the other.

## Required Dependency: Consensus

The **Consensus plugin is required** for this workflow. Before the first tool call:

1. Inspect the tools available in the current conversation for the Consensus search tool.
2. If Consensus is installed and available, use it for every academic lookup in this workflow. Also check for the other Consensus tools this skill names.
3. If Consensus is unavailable, use ChatGPT's plugin-install request control to prompt the user to install the Consensus plugin and add it to the conversation when that control can resolve Consensus. Otherwise, tell the user that Consensus is required, ask them to install and authorize it and add it to the conversation, and pause the workflow.
4. After installation or authorization, confirm that the Consensus search tool is available before continuing. If the user says it has been installed, inform them that they can add it to the conversation by clicking the '+' button on the message bar or by tagging @Consensus

Do not silently substitute general web search, model knowledge, or another scholarly search provider for Consensus.

---

## Data Integrity Principles

**Source discipline:**
- Trial facts must come from `search_trials` or `get_trial` in this session.
- Paper facts must come from `search`, `get_thread`, or `get_full_text` in this session.
- Publication PMIDs on a trial record are identifiers, not abstracts. Look the papers up before you summarize findings.
- Do not invent NCT IDs, enrollment numbers, or PMIDs.

**Counting discipline:**
- Track trials returned, trials opened with `get_trial`, papers found for those trials, and papers kept in the summary.

**Tool constraints:**
- `search_trials` and `get_trial` need a signed-in Consensus account or an API key. They work on Free.
- `search_trials` takes `query`, at least one filter, or both. `page_size` is 1 to 25. There is no `page` parameter.
- Put every filter in one `search_trials` call.
- `get_trial` is free and limited to 1 call per second. Open trials one at a time.
- `search_trials` counts toward plan usage, like a search.
- Paper search rate limit: 1 call per second.

---

## Error Handling

1. **On failure:** wait 3 seconds, retry the same call once.
2. **Log every failure.**
3. **After 3 consecutive failures:** stop and report what you have.
4. **If an NCT ID is not found:** say so. Do not replace it with a similarly named trial without telling the user.

---

## Workflow

### Phase 1: Scope

Ask what the user needs:
- a landscape (recruiting trials, Phase 3, one sponsor class, one country)
- one named trial or NCT ID
- published results for trials already found

Confirm filters before searching: condition or drug, phase, status, sponsor class, country, whether results are posted, start-date window.

### Phase 2: Search the registry

If the user gave an NCT ID, call `get_trial` and skip the landscape search unless they also want similar trials.

Otherwise call `search_trials` once with the confirmed query and filters. Show the trials: title, NCT ID, status, phase, sponsor, enrollment, whether results are posted, and result PMIDs when present.

If more trials match, say so. Narrow the filters or raise `page_size` up to 25. Do not invent a second page.

Ask which trials to open in full. Default: the top 3, or every trial the user named.

### Phase 3: Read each trial record

Call `get_trial` for each chosen NCT ID, one at a time, waiting 1 second between calls.

Keep:
- official title, design, eligibility
- primary and secondary outcomes
- countries and site count
- `Publications (PubMed IDs)`, including those marked `(results)`
- why the trial stopped, if it did

### Phase 4: Find the papers

For each opened trial, search for the papers. Prefer, in order:

1. The NCT ID as the `search` query
2. The trial acronym, if the record has one
3. The official title plus the intervention

Use one search per trial. If a Thread is available and the user wants a synthesis across several trials, start **one** Thread whose brief lists every NCT ID and asks which papers report each trial. Poll until `idle`.

Match papers to trials by NCT ID, acronym, or title. If a paper cannot be tied to a trial from the Consensus result, leave it unmatched and say so.

`get_trial` does not return abstracts. Do not summarize efficacy from the registry brief alone when the user asked what the trial found. Use the papers.

### Phase 5: Write the map

Reply in chat, or write a Word document if the user asked for a file and you can create one.

1. **Question and filters**
2. **Trial table** — NCT ID, status, phase, sponsor, enrollment, results posted
3. **Opened records** — eligibility, primary outcomes, publication PMIDs
4. **Linked papers** — title, year, Consensus link, takeaway, which NCT ID they report
5. **Unmatched trials** — registry records with no paper found in this session
6. **Gaps** — missing tools, failed calls, plan limits
7. **Audit Log** — trial searches, `get_trial` calls, paper searches, papers kept

Cite trials by NCT ID. Cite papers with their Consensus links.

---

## Fallbacks

| Available tools | What to do |
|---|---|
| `search_trials` and `get_trial` | Run the registry steps, then link papers. |
| `search` only | Say trial tools need a signed-in account. A paper search can still find published trial reports, labeled as papers, not as a registry landscape. |
| No Consensus tools | Ask the user to connect Consensus. Do not reconstruct NCT records from model knowledge. |
