"""Call Consensus MCP tools beyond a single search.

Connects the same way as python_client.py, then walks a short workflow:
usage, search, citations, Library collections, clinical trials, a Thread,
and a small extraction table. Tools the current key cannot use are skipped.

    pip install "mcp>=2"
    export CONSENSUS_API_KEY="your-key"   # from https://consensus.app/api-mcp
    python python_workflow.py "Does creatine improve cognition?"
    python python_workflow.py --skip-thread --skip-extraction "creatine cognition"

Search, Threads, citations, trials and extractions count toward plan usage.
get_usage, list_collections, get_trial and get_extraction are free.
Library and extraction tools need a personal API key, not an organization key.
get_citations needs a paid plan. A standard Thread usually finishes in under a minute.
"""

import argparse
import asyncio
import json
import os
import re
import sys
import time

from mcp import ClientSession
from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client

SERVER_URL = "https://mcp.consensus.app/mcp"
PAPER_ID = re.compile(r"^\s*id:\s*(\S+)", re.MULTILINE)
NCT_ID = re.compile(r"NCT ID:\s*(NCT\d{8})", re.IGNORECASE)
RATE_LIMIT_SECONDS = 1


def text_blocks(result) -> str:
    parts = []
    for block in result.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return "\n".join(parts)


def parse_json_payload(text: str):
    start = text.find("{")
    if start < 0:
        return None
    try:
        payload, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return None
    return payload


def payload_of(result):
    structured = getattr(result, "structured_content", None)
    if structured:
        return structured
    return parse_json_payload(text_blocks(result))


def print_result(title: str, result) -> str:
    print(f"== {title} ==")
    if getattr(result, "is_error", False) or getattr(result, "isError", False):
        print("Tool error:")
    text = text_blocks(result)
    print(text or "(no text content)")
    print()
    return text


async def call(session: ClientSession, name: str, arguments: dict | None = None):
    result = await session.call_tool(name, arguments or {})
    await asyncio.sleep(RATE_LIMIT_SECONDS)
    return result


async def poll_until(session, tool: str, arguments: dict, done, timeout: float, interval: float):
    deadline = time.monotonic() + timeout
    last = None
    payload = {}
    while time.monotonic() < deadline:
        last = await call(session, tool, arguments)
        payload = payload_of(last) or {}
        if done(payload, last):
            return last, payload
        wait = payload.get("poll_after_seconds") or interval
        await asyncio.sleep(wait)
    return last, payload


async def run_workflow(query: str, skip_thread: bool, skip_extraction: bool) -> None:
    api_key = os.environ.get("CONSENSUS_API_KEY")
    if not api_key:
        sys.exit("Set CONSENSUS_API_KEY (create one at https://consensus.app/api-mcp).")
    headers = {"Authorization": f"Bearer {api_key}"}

    async with create_mcp_http_client(headers=headers) as http_client:
        async with streamable_http_client(SERVER_URL, http_client=http_client) as streams:
            read_stream, write_stream = streams[0], streams[1]
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                listed = await session.list_tools()
                available = {tool.name for tool in listed.tools}
                print("Tools:", ", ".join(tool.name for tool in listed.tools))
                print()

                if "get_usage" in available:
                    print_result("get_usage", await call(session, "get_usage"))
                else:
                    print("Skipping get_usage: tool not listed for this key.\n")

                search = await call(session, "search", {"query": query, "page_size": 5})
                search_text = print_result("search", search)
                paper_ids = PAPER_ID.findall(search_text)[:5]
                if paper_ids:
                    print("Paper ids:", ", ".join(paper_ids))
                    print()

                if "get_citations" in available and paper_ids:
                    print_result(
                        "get_citations",
                        await call(session, "get_citations", {"paper_ids": paper_ids[:2], "page_size": 5}),
                    )
                else:
                    print("Skipping get_citations: needs a paid plan and at least one paper id.\n")

                if "list_collections" in available:
                    print_result("list_collections", await call(session, "list_collections"))
                else:
                    print("Skipping list_collections: needs a personal API key.\n")

                nct_id = None
                if "search_trials" in available:
                    trials = await call(
                        session,
                        "search_trials",
                        {"query": query, "page_size": 3},
                    )
                    trials_text = print_result("search_trials", trials)
                    match = NCT_ID.search(trials_text)
                    nct_id = match.group(1).upper() if match else None
                else:
                    print("Skipping search_trials: needs a signed-in account or API key.\n")

                if nct_id and "get_trial" in available:
                    print_result("get_trial", await call(session, "get_trial", {"nct_id": nct_id}))
                elif "get_trial" in available:
                    print("Skipping get_trial: search_trials returned no NCT ID.\n")

                if skip_thread:
                    print("Skipping create_thread (--skip-thread).\n")
                elif "create_thread" in available and "get_thread" in available:
                    created = await call(
                        session,
                        "create_thread",
                        {
                            "input_message": (
                                f"{query}\n\n"
                                "Write a short cited answer. Prefer human studies. "
                                "Name the papers you rely on."
                            ),
                            "effort": "standard",
                        },
                    )
                    created_text = print_result("create_thread", created)
                    thread = payload_of(created) or {}
                    thread_id = thread.get("thread_id")
                    if not thread_id:
                        print("Thread create did not return a thread_id; not retrying.\n")
                    else:
                        timeout = float(thread.get("max_wait_seconds") or 180)
                        interval = float(thread.get("poll_after_seconds") or 5)
                        print(f"Polling get_thread every {interval:.0f}s...\n")
                        poll_args = {"thread_id": thread_id}
                        if thread.get("interaction_id"):
                            poll_args["interaction_id"] = thread["interaction_id"]
                        polled, payload = await poll_until(
                            session,
                            "get_thread",
                            poll_args,
                            lambda data, _result: data.get("status") in {"idle", "failed"},
                            timeout,
                            interval,
                        )
                        if polled is None:
                            print("Thread poll timed out.\n")
                        else:
                            print_result("get_thread", polled)
                            if payload.get("status") == "failed":
                                print("Thread failed.\n")
                else:
                    print("Skipping Threads: needs a signed-in account or API key.\n")

                if skip_extraction:
                    print("Skipping extraction (--skip-extraction).\n")
                elif (
                    "create_extraction" in available
                    and "get_extraction" in available
                    and paper_ids
                ):
                    created = await call(
                        session,
                        "create_extraction",
                        {
                            "name": f"PICO: {query}"[:255],
                            "paper_ids": paper_ids[:2],
                            "columns": [
                                {"preset": "population"},
                                {"preset": "intervention"},
                                {"preset": "comparison"},
                                {"preset": "outcome_measured"},
                            ],
                        },
                    )
                    print_result("create_extraction", created)
                    extraction = payload_of(created) or {}
                    extraction_id = extraction.get("extraction_id")
                    if not extraction_id:
                        print("Extraction create did not return an extraction_id; not retrying.\n")
                    else:
                        print("Polling get_extraction every 5s...\n")
                        polled, payload = await poll_until(
                            session,
                            "get_extraction",
                            {"extraction_id": extraction_id},
                            lambda data, _result: data.get("status") == "complete",
                            180,
                            5,
                        )
                        if polled is None:
                            print("Extraction poll timed out.\n")
                        else:
                            print_result("get_extraction", polled)
                            if payload.get("usage_limit_reached"):
                                print("Usage ran out before every cell finished.\n")
                else:
                    print("Skipping extraction: needs a personal API key and paper ids.\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a Consensus MCP workflow beyond search.")
    parser.add_argument("query", nargs="*", help="Research question")
    parser.add_argument("--skip-thread", action="store_true", help="Do not start a Thread")
    parser.add_argument(
        "--skip-extraction",
        action="store_true",
        help="Do not create an extraction table",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    query = " ".join(args.query) or "Does creatine improve cognition?"
    asyncio.run(run_workflow(query, args.skip_thread, args.skip_extraction))
