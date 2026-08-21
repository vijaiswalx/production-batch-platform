# Source catalog

| Source | Endpoint / file | Auth | Cadence | Extractor |
|--------|-----------------|------|---------|-----------|
| accounts | `jsonplaceholder.typicode.com/users` | public | daily | `extract_accounts.py` |
| engagement | `…/posts` | public | daily | `extract_engagement.py` |
| tasks | `…/todos` | public | daily | `extract_tasks.py` |
| geo | `www.apicountries.com/countries` | public | daily | `extract_geo.py` |
| fx | `api.frankfurter.app` | public | daily | `extract_fx.py` |
| partner_metrics | `httpbin.org/headers` | **API key** (`X-API-Key`) | daily | `extract_partner_metrics.py` |
| crm_events | `httpbin.org/bearer` | **Bearer** | daily | `extract_crm_events.py` |
| segment_tiers | `data/reference/segment_tiers.xlsx` | file | on change | `extract_segment_tiers.py` |

Secrets: `.env` from `.env.example` — never commit real keys.
