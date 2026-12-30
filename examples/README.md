# Consensus MCP examples

## Python client

[`python_client.py`](python_client.py) connects to the hosted Consensus MCP server (`https://mcp.consensus.app/mcp`) with the [official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), lists its tools, and runs a `search`. Use it as a starting point for your own agent, or to check your API key works.

```bash
pip install "mcp>=2"
export CONSENSUS_API_KEY="your-key"   # create one at https://consensus.app/api-mcp
python python_client.py "Does creatine improve cognition?"
```

[`python_workflow.py`](python_workflow.py) uses the same connection, then calls tools beyond `search`: `get_usage`, `get_citations`, `list_collections`, `search_trials`, `get_trial`, a `standard` Thread, and a small PICO extraction table. Tools the current key cannot use are skipped. Pass `--skip-thread` or `--skip-extraction` to keep a run shorter.

```bash
python python_workflow.py "Does creatine improve cognition?"
python python_workflow.py --skip-thread --skip-extraction "creatine cognition"
```

The key is sent as `Authorization: Bearer <key>`. MCP calls share one monthly pool with the [Consensus API](https://github.com/Consensus-NLP/consensus-api). Library and extraction tools need a personal API key. `get_citations` needs a paid plan.

Calling the API directly instead of over MCP? See the [Consensus API Python examples](https://github.com/Consensus-NLP/consensus-api/tree/main/examples).
