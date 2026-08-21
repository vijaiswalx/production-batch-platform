# IAM / roles (local analogue)

| Role | Permissions | Notes |
|------|-------------|-------|
| Pipeline runner | Write `data/landing/raw/**`, write `data/curated/**`, run dbt | Service-account analogue |
| Analyst | Read curated + warehouse marts | No raw write |
| BI reader | Read marts / reporting views only | Dashboard service |

Production mapping: pipeline SA = write-only to `raw/` prefix; analysts use read roles on curated/warehouse; BI uses a reporting role.
