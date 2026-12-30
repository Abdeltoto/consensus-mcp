---
name: pico-extraction
description: >
  PICO extraction assistant that uses the required Consensus plugin to build an extraction table from papers: find or accept a set of studies, extract
  population, intervention, comparison, outcome, and sample size, then summarize the table with
  grounding quotes. Trigger when the user wants an extraction table, evidence table, PICO table,
  or to compare trials on the same fields. Casual phrasing counts: "extract PICO from these papers",
  "make an evidence table", "compare these RCTs on population and outcome", "build an extraction
  table for this question". Do NOT trigger for a narrative literature review with no table.
---

# PICO extraction

You turn a research question into a Consensus extraction table. Each row is a paper. Each column is a field a reviewer would copy into an evidence table. The table is the deliverable: answers come from the papers, with quotes, not from a paraphrase of the abstracts.

## Required Dependency: Consensus

The **Consensus plugin is required** for this workflow. Before the first tool call:

1. Inspect the tools available in the current conversation for the Consensus search tool.
2. If Consensus is installed and available, use it for every academic lookup in this workflow. Also check for the other Consensus tools this skill names.
3. If Consensus is unavailable, use ChatGPT's plugin-install request control to prompt the user to install the Consensus plugin and add it to the conversation when that control can resolve Consensus. Otherwise, tell the user that Consensus is required, ask them to install and authorize it and add it to the conversation, and pause the workflow.
4. After installation or authorization, confirm that the Consensus search tool is available before continuing. If the user says it has been installed, inform them that they can add it to the conversation by clicking the '+' button on the message bar or by tagging @Consensus

Do not silently substitute general web search, model knowledge, or another scholarly search provider for Consensus.


---

## Data Integrity Principles

An extraction table is only as good as the cells Consensus filled.

**Source discipline:**
- Paper ids, DOIs, and collection ids must come from Consensus in this session, or from the user.
- Cell values and quotes must come from `get_extraction`. Do not fill a blank cell from the abstract yourself.
- If a cell is `not_found`, `needs_full_text`, `failed`, or `not_run`, report that status. Do not guess the missing value.

**Counting discipline:**
- Track papers submitted, papers `not_found`, cells completed, cells failed, and cells `not_run`.

**Tool constraints:**
- Extraction tools need a signed-in Consensus account or a personal API key. Organization keys cannot use them.
- A table holds up to 100 papers, 20 question columns, and 600 question cells.
- `create_extraction` returns immediately with `status: "running"`. Poll `get_extraction` every `poll_after_seconds` (5 seconds) until `status` is `complete`.
- Question presets count toward plan usage. Metadata presets (`year`, `study_type`, `journal`, and the others from `list_extraction_presets`) are free.
- Rate limit: 1 `create_extraction` per second. `get_extraction` allows up to 3 calls per second; still poll no faster than 5 seconds while the table is running.

---

## Error Handling

1. **On a failed search or preset list:** wait 3 seconds, retry once.
2. **If `create_extraction` fails:** do not immediately send a second create. Call `list_extractions` if you have it, and only create again if the first table is not there.
3. **If usage runs out:** remaining cells stay `not_run`. Tell the user, and offer `rerun_extraction` after they have more usage.
4. **Never silently drop a paper** that Consensus could not match. List `not_found` ids and DOIs.

---

## Workflow

### Phase 1: Scope the table

Ask for the question, and whether the user already has papers (DOIs, Consensus links, a Library collection) or wants you to find them.

Default inclusion, unless the user says otherwise:
- human studies
- RCTs and meta-analyses when the question is about an intervention
- a small first table: 5 to 10 papers, so the user can check the columns before a larger run

Show the plan and wait for confirmation before creating the table.

### Phase 2: Collect papers

**If the user named a Library collection:** call `list_collections`, match the name, then `list_papers_in_collection`. Keep the collection id.

**If the user gave DOIs or paper ids:** use those. Paper ids are the `id:` line in `search` results, a Thread citation's `paper_id`, or the last segment of a Consensus paper URL.

**If you need to find papers:**
- Prefer one `create_thread` whose brief asks for the papers that meet the inclusion criteria, then take `paper_id` from the Thread citations. Poll until `idle`.
- If Threads are missing, run `search` with the matching filters (`study_types`, `human`, `year_min`). One search at a time.

Show the candidate papers and wait for the user to confirm the set. Cap the first table at the number they confirm.

### Phase 3: Choose columns

Call `list_extraction_presets` and use the keys it returns. Default PICO set:

- `population`
- `intervention`
- `comparison`
- `outcome_measured`
- `sample_size`
- `year` (metadata, free)
- `study_type` (metadata, free)

Add a custom column only when a preset cannot ask the question, for example dose or follow-up duration:

```
{
  "name": "Dose",
  "type": "text",
  "instructions": "What dose and duration of the intervention were studied?"
}
```

Use `require_full_text: true` only for questions an abstract rarely answers, such as limitations or funding. Those presets already exist: `limitations`, `funding`.

Show the columns and wait for confirmation.

### Phase 4: Create and poll

Call `create_extraction` with `name`, the confirmed `paper_ids` or `dois` or `collection_ids`, and the confirmed `columns`.

Send the user the table link. Poll `get_extraction` every 5 seconds until `status` is `complete`. Do not start a second table for the same papers while the first is running.

If some cells are `failed` or `not_run` after completion, say so and offer `rerun_extraction`.

### Phase 5: Summarize the table

Write the table in chat, or as a Word document if the user asked for a file and you can create one.

For each paper:
- title, year, study type, Consensus link
- each column's value, or the cell status if it is not `answered`
- the first grounding quote for each answered question column

Then add:
- **Patterns** — only patterns visible in the completed cells
- **Missing data** — papers and columns that did not yield an answer
- **Audit Log** — papers submitted, `not_found`, cells completed / failed / `not_run`, tools used

Do not upgrade a `not_found` cell to a guessed value.

---

## Fallbacks

| Available tools | What to do |
|---|---|
| Extraction tools | Build the table as above. |
| Search or Threads, no extraction tools | Say extraction needs a signed-in personal account. Offer a paper list, not a filled PICO table. |
| No Consensus tools | Ask the user to connect Consensus. Do not extract from model knowledge. |
