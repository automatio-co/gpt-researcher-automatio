# gpt-researcher-automatio

[Automatio](https://automatio.ai) web search and page reading for [GPT Researcher](https://github.com/assafelovic/gpt-researcher).

```bash
pip install gpt-researcher-automatio
export AUTOMATIO_API_KEY="your-automatio-api-key"
export RETRIEVER=automatio
export SCRAPER=automatio   # optional: read the pages through Automatio too
```

Create a key at [automatio.ai/integrations](https://automatio.ai/integrations?tab=api-keys). Each search and each page read is one API call and uses credits on your Automatio account; new accounts start with free credits.

- `RETRIEVER=automatio` returns links with their title and snippet. Domains passed as `query_domains` are added to the query as `site:` filters.
- `SCRAPER=automatio` returns the text of each page.
- On a missing key or a failed request both log a warning and return nothing, so one failing provider does not stop a research run.

API reference: https://automatio.ai/openapi.json. Questions: support@automatio.ai.
