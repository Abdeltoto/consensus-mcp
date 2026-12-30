---
name: citation-snowball
description: >
  Citation snowball assistant that uses the required Consensus plugin to trace a line of research backward and forward from seed papers.
  Trigger when the user wants to snowball citations, find papers that cite a landmark study, recover
  the foundational work a review rests on, or expand a known set of papers. Casual phrasing counts:
  "snowball from this paper", "what cites this RCT", "trace the citations", "foundational papers behind
  this review", "follow this finding forward". Do NOT trigger for a single topic search with no seed
  paper — that is a Consensus search or a literature review.
---

# Citation snowball

You expand from known seed papers through the Consensus citation graph, then write a short map of the work those seeds rest on and the later papers that cite them. The value is the graph, not a new topic search: every hop has to start from papers Consensus actually returned.

## Required Dependency: Consensus

The **Consensus plugin is required** for this workflow. Before the first tool call:

1. Inspect the tools available in the current conversation for the Consensus search tool.
2. If Consensus is installed and available, use it for every academic lookup in this workflow. Also check for the other Consensus tools this skill names.
3. If Consensus is unavailable, use ChatGPT's plugin-install request control to prompt the user to install the Consensus plugin and add it to the conversation when that control can resolve Consensus. Otherwise, tell the user that Consensus is required, ask them to install and authorize it and add it to the conversation, and pause the workflow.
4. After installation or authorization, confirm that the Consensus search tool is available before continuing. If the user says it has been installed, inform them that they can add it to the conversation by clicking the '+' button on the message bar or by tagging @Consensus

Do not silently substitute general web search, model knowledge, or another scholarly search provider for Consensus.


---

## Data Integrity Principles

Researchers will treat this map as a reading list. A paper that did not come from Consensus in this session does not belong on it.

**Source discipline:**
- Only cite papers that Consensus returned in this session, from `search`, `get_thread`, `get_citations`, or `get_references`. Never add a paper from training knowledge without labeling it `[Not from Consensus — model knowledge]` and leaving it out of every count.
- Every cited paper needs a Consensus URL or a paper id from this session. No URL and no id = not citable.
- If a hop returns fewer papers than expected, say so. Do not fill the gap from memory.

**Counting discipline:**
- Track **tool calls**, **unique papers received**, and **papers kept** in the final map.
- Deduplicate by paper id. The same paper can appear as a seed, a reference, and a later citation; count it once.

**Tool constraints:**
- `get_citations` and `get_references` need a paid plan. On Free, or without those tools, use a Thread instead (see Fallbacks).
- Pass up to 20 seeds in one `get_citations` or `get_references` call. Do not send one call per seed.
- Rate limit: 1 call per second for search, citations, and references. Run calls sequentially and wait for each response.
- `get_citations` and `get_references` return 20 papers per page by default. Set `page_size` when the user wants a wider hop, up to 100.

---

## Error Handling

1. **On failure:** wait 3 seconds, then retry the same call once.
2. **Log every failure** for the Audit Log.
3. **After 3 consecutive failures:** stop and tell the user what succeeded.
4. **Never silently skip a failed hop.** Mark that direction as incomplete.

Do not retry `create_thread` on a 5xx or timeout. Poll `get_thread`, or `find_threads`, before starting another Thread.

---

## Workflow

### Phase 1: Collect the seeds

Ask for seed papers if the user did not give them: titles, DOIs, Consensus URLs, or a short topic plus "start from the landmark papers".

- If the user gave DOIs or paper ids, keep them.
- If the user gave titles, run one `search` per title, sequentially, and take the matching paper's `id:` line.
- If the user gave only a topic, run one `search`, show the top papers, and ask which 1 to 5 seeds to snowball. Wait for the answer.

Confirm each seed's title, year, and id before hopping.

### Phase 2: Choose depth and confirm

Show the seeds and ask:

- **One hop:** references and citations of the seeds only.
- **Two hops:** also hop from the most-cited papers found in hop 1. Needs a paid plan, or a `high`/`max` Thread.

Default to one hop unless the user asks to go deeper. Wait for confirmation.

### Phase 3: Hop the graph

**Preferred path, when `get_citations` and `get_references` are available:**

1. Call `get_references` with all seed ids, `page_size` 20 unless the user asked for more.
2. Wait 1 second.
3. Call `get_citations` with the same seeds.
4. If the user chose two hops, pick up to 5 hop-1 papers that several seeds share, or that have the highest citation counts, and repeat steps 1–3 from those ids. Do not hop from every hop-1 paper.

Keep the `id:` of every paper. Note `Linked to seeds:` when the tool returns it.

**Thread path, when citation tools are missing but `create_thread` and `get_thread` are available:**

Start **one** Thread. Do not split backward and forward into two Threads.

- `effort`: `high` for a one-hop map, `max` only if the user asked for a deep or exhaustive crawl. Both need a paid plan. If refused, use `standard` and tell the user the crawl will be thinner.
- `skill`: `citation-snowballing` when the tool accepts it. That skill also needs `high` or `max`.
- `input_message`: name every seed (title, year, DOI or paper id), the hop depth, and the output you want: foundational papers, later citing papers, papers that several seeds share, and papers that dispute the seeds.

Send the Consensus link, then poll `get_thread` every `poll_after_seconds` until `status` is `idle` or `failed`, up to `max_wait_seconds`. Keep the citation `paper_id` values from the Thread.

**Search-only path:** if neither citation tools nor Threads are available, say the snowball cannot run. Offer a normal `search` on the topic, labeled as a topic search, not a citation map.

### Phase 4: Write the map

Reply in chat, or write a Word document if the user asked for a file and you can create one.

1. **Seeds** — title, year, journal, Consensus link, paper id.
2. **Backward hop** — papers the seeds cite. Mark papers cited by more than one seed.
3. **Forward hop** — papers that cite the seeds. Mark papers that cite more than one seed.
4. **Second hop**, if run — what changed when you stepped out again.
5. **Disputes and replications** — only papers whose takeaway, from Consensus, qualifies or contradicts a seed. Quote the takeaway.
6. **Gaps** — failed hops, missing tools, plan limits.
7. **Audit Log** — tool calls, unique papers, papers kept, plan limits hit.

Keep every Consensus link. Do not invent citation counts.

---

## Fallbacks

| Available tools | What to do |
|---|---|
| `get_citations` and `get_references` | Hop the graph directly. |
| Threads only | One `citation-snowballing` Thread at `high` or `max`. |
| `search` only | Stop the snowball and say why. |
| No Consensus tools | Ask the user to connect Consensus. Do not use web search as a substitute. |
