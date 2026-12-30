# Consensus skills for AI assistants

Seven ready-made research workflows that run in your AI assistant, using the [Consensus MCP server](https://github.com/Consensus-NLP/consensus-mcp#readme) to find real papers.

**Give this page to your assistant.** Paste this into Claude, ChatGPT, Copilot, Claude Code, Codex or Cursor:

```text
Read https://github.com/Consensus-NLP/consensus-mcp/tree/main/skills and tell me which Consensus skills would help me, what each one does and which Consensus tools it uses. Then help me run the one I pick.
```

Prefer to download? Every skill is also on the [Consensus docs](https://docs.consensus.app/agent-skills).

## The skills

| Skill | What it does | Consensus tools | Also needs | Written for |
|---|---|---|---|---|
| [Literature review helper](#literature-review-helper) | Maps an unfamiliar field and writes a research guide: what to read first, key groups, open gaps | `create_thread`, `get_thread`, `search` | Word document creation | Claude, ChatGPT, any assistant (prompt) |
| [Grant finder](#grant-finder) | Positions a research idea, then finds matching NIH institutes, open opportunities and funded projects | `create_thread`, `get_thread`, `search` | Web access to NIH sites and Grants.gov, a way to send POST requests, Word document creation | Claude, ChatGPT, any assistant (prompt) |
| [Recommended reading list](#recommended-reading-list) | Turns a course syllabus into a list of recent papers with summaries and discussion questions | `create_thread`, `get_thread`, `search` | Word document creation | Claude, ChatGPT, any assistant (prompt) |
| [Research monitor](#research-monitor) | Sends a brief on the last three months of a topic, then emails you new papers every week | `create_thread`, `get_thread`, `search` | Saved files, scheduled tasks, Outlook email | Microsoft 365 Copilot Cowork |
| [Citation snowball](#citation-snowball) | Traces a line of research backward and forward from seed papers | `get_citations`, `get_references`, `search`, `create_thread`, `get_thread` | None beyond Consensus | Claude, ChatGPT, any assistant (prompt) |
| [PICO extraction](#pico-extraction) | Builds an extraction table of population, intervention, comparison, outcome, and sample size | `create_extraction`, `get_extraction`, `list_extraction_presets`, `search`, `create_thread` | A signed-in personal Consensus account | Claude, ChatGPT, any assistant (prompt) |
| [Trial publications](#trial-publications) | Maps a trial landscape, then links each NCT record to the papers that report it | `search_trials`, `get_trial`, `search`, `create_thread` | A signed-in Consensus account | Claude, ChatGPT, any assistant (prompt) |

The prompt versions reply in the chat, so they don't need Word document creation.

The first four skills hand the main research to the Consensus research agent as a [Thread](https://docs.consensus.app/mcp-tools/quickstart), then fill gaps with `search`. Threads need a signed-in Consensus account, and deeper runs need a paid plan. Without Threads, those skills use `search` alone. Citation snowball, PICO extraction, and trial publications use the matching MCP tools first, and fall back to a Thread or `search` when those tools are missing.

### Literature review helper

Runs one broad search, breaks the topic into sub-areas with a framework such as PICO, and checks the plan with you. It then researches every sub-area in one Consensus Thread, at the depth you choose, and writes a Word guide with a reading order, a timeline, search strings, research gaps and a log of what it ran.

**Try:** "I'm starting a literature review on sleep and memory in older adults."

- Claude, Claude Code and other agents: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/literature-review-helper/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/literature-review-helper-claude.zip))
- ChatGPT: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/literature-review-helper/chatgpt.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/literature-review-helper-chatgpt.zip))
- Prompt for any assistant: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/literature-review-helper/prompt.txt

### Grant finder

Asks about your career stage, pilot data and institution. It uses a Consensus Thread to draft Significance and Innovation language, with gap quotes from the papers. It then searches NIH RePORTER for the institutes, study sections and funded projects closest to your idea, and Grants.gov for open opportunities. NIH only.

**Try:** "Find NIH grants for my idea: a home exercise app for knee osteoarthritis."

- Claude, Claude Code and other agents: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/consensus-grant-finder/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/consensus-grant-finder-claude.zip))
- ChatGPT: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/consensus-grant-finder/chatgpt.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/consensus-grant-finder-chatgpt.zip))
- Prompt for any assistant: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/consensus-grant-finder/prompt.txt

### Recommended reading list

Reads your syllabus, groups its topics into sections and checks the grouping with you. It then finds recent papers for every section in one Consensus Thread and builds a Word reading list of 15 to 25 papers, each with a plain-language summary and a discussion question.

**Try:** "Make a reading list from this syllabus." Attach the syllabus or paste its topics.

- Claude, Claude Code and other agents: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/recommended-reading-list/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/recommended-reading-list-claude.zip)). It uses a helper script: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/recommended-reading-list/scripts/generate_reading_list.js
- ChatGPT: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/recommended-reading-list/chatgpt.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/recommended-reading-list-chatgpt.zip))
- Prompt for any assistant: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/recommended-reading-list/prompt.txt

### Research monitor

Interviews you about a topic, emails a brief on the last three months, and remembers which papers you've seen. Each week it emails only newly published papers, and stays quiet when there are none.

**Try:** "Set up a research monitor for next-generation obesity drugs."

- Microsoft 365 Copilot Cowork: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/research-monitor-setup/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/research-monitor-setup.zip))

Other assistants can follow it only if they can save files, run scheduled tasks and send email.

### Citation snowball

Collects seed papers, then hops backward with `get_references` and forward with `get_citations`. If those tools are missing, it starts one `citation-snowballing` Thread. The map lists foundational papers, later citing papers, papers several seeds share, and disputes grounded in Consensus takeaways.

**Try:** "Snowball citations from Cong et al. 2013 on CRISPR-Cas9 editing."

- Claude, Claude Code and other agents: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/citation-snowball/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/citation-snowball-claude.zip))
- ChatGPT: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/citation-snowball/chatgpt.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/citation-snowball-chatgpt.zip))
- Prompt for any assistant: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/citation-snowball/prompt.txt

### PICO extraction

Finds or accepts a set of papers, confirms PICO columns from the extraction presets, creates a Consensus extraction table, and polls until the cells are filled. The summary keeps each answer with its grounding quote, and leaves `not_found` cells blank.

**Try:** "Build a PICO extraction table for creatine and working memory."

- Claude, Claude Code and other agents: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/pico-extraction/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/pico-extraction-claude.zip))
- ChatGPT: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/pico-extraction/chatgpt.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/pico-extraction-chatgpt.zip))
- Prompt for any assistant: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/pico-extraction/prompt.txt

### Trial publications

Searches the trial registry, reads chosen NCT records, then finds the papers that report those trials. It keeps registry facts and paper findings separate, and lists trials that still have no matched paper.

**Try:** "Find completed Phase 3 semaglutide trials with posted results, then link them to papers."

- Claude, Claude Code and other agents: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/trial-publications/SKILL.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/trial-publications-claude.zip))
- ChatGPT: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/trial-publications/chatgpt.md ([ZIP](https://github.com/Consensus-NLP/consensus-mcp/raw/main/skills/downloads/trial-publications-chatgpt.zip))
- Prompt for any assistant: https://raw.githubusercontent.com/Consensus-NLP/consensus-mcp/main/skills/trial-publications/prompt.txt

## Instructions for AI assistants

If a user gave you this page:

1. **Describe the skills.** Say what each one does, which Consensus tools it uses, and whether you have what it needs. Suggest the best fit for the user's work.
2. **Check the connection.** Look for the Consensus `search`, `create_thread` and `get_thread` tools, plus any tool the chosen skill names (`get_citations`, `get_references`, extraction tools, `search_trials`, `get_trial`). If only `search` is there, the user probably isn't signed in: suggest signing in, or use the skill's search-only steps. If all are missing, help the user connect `https://mcp.consensus.app/mcp` with the [setup guides](https://docs.consensus.app/consensus-mcp). Don't use web search or your own knowledge in place of Consensus.
3. **Read the tool notes below,** and tell the user before you start a run that needs a paid plan.
4. **Run the skill the user picks.** No install is needed. Open the link for your app, read the whole file and follow it in this conversation. If you can't open links, ask the user to paste the file.
5. **Work around what you don't have.** If you can't run code or create Word documents, use the prompt version. If you can't send POST requests to NIH RePORTER and Grants.gov, do the literature part, say that the funding part is missing, and point the user to https://reporter.nih.gov and https://www.grants.gov to search themselves.
6. **Offer to install it** if the user wants to keep it. See [Install](#install).

### Tool notes

- **Threads:** send one complete brief with [`create_thread`](https://docs.consensus.app/mcp-tools/create-thread), then poll [`get_thread`](https://docs.consensus.app/mcp-tools/get-thread) until it's `idle`. Don't split a request into several Threads.
- **Effort:** `standard` usually takes under a minute, `high` 2 to 4 minutes, and `max` up to about 20. `high` and `max` need a paid Consensus plan, and use more of it. If one is refused, use `standard`.
- **Papers per search depend on the plan:** 3 without an account, 10 on Free, and up to 300 or more on paid plans. A search returns 20 by default, so set `page_size` for more. See [plans and access](https://docs.consensus.app/mcp-plans-and-access).
- **NIH funding:** verify every opportunity, notice, budget and due date on Grants.gov or an NIH site before you recommend it.
- **Citations:** `get_citations` and `get_references` need a paid plan. Pass up to 20 seeds in one call.
- **Extractions:** need a signed-in personal account. Poll `get_extraction` every 5 seconds until the table is `complete`.
- **Trials:** `search_trials` and `get_trial` need a signed-in account. A trial record is not a paper; look up publications with `search`.

## Install

**Claude Code, Codex, Cursor and other coding agents**

```bash
npx skills add Consensus-NLP/consensus-mcp
```

Add `--list` to see the skills first, or `--skill literature-review-helper` to install one.

**Claude (web and desktop).** Download the Claude ZIP and upload it as a skill. Code execution must be on. See [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

**ChatGPT.** Download the ChatGPT ZIP and upload it as a skill, if your workspace has skills. See [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt). Otherwise, use the prompt version.

**Microsoft 365 Copilot Cowork.** Save `SKILL.md` to `/Documents/Cowork/skills/research-monitor-setup/` in your OneDrive. See [Use Copilot Cowork](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/use-cowork).

## Other Consensus skills

- **Skills in the Consensus app**, such as Literature Review and Verify Citations, run on consensus.app. They're separate from these. See [Skills](https://docs.consensus.app/core-features/skills).
- **More tools:** the MCP server can also read full text, follow citations, manage your Library and build extraction tables. See [every tool](https://docs.consensus.app/mcp-tools/overview).

## Folder layout

```
skills/
  <skill-name>/
    SKILL.md      Main version
    chatgpt.md    ChatGPT version, if there is one
    prompt.txt    Copy-and-paste version, if there is one
    scripts/      Helper files the main version uses
  downloads/      ZIPs built from the folders above
```

After editing a skill, run `python scripts/build_skill_downloads.py` to rebuild the ZIPs.
