```mermaid
flowchart LR
    shop owner[Shop Owner] -->|many-visits|> accounts clerk[Accounts Clerk]
    shop owner[Shop Owner] -->|payment-limits|> licence officer[Licence Officer]
    shop owner[Shop Owner] -->|payment-limits|> accounts clerk[Accounts Clerk]
    shop owner[Shop Owner] -->|manual-handoffs|> licence officer[Licence Officer]
    shop owner[Shop Owner] -->|missing-documents|> licence officer[Licence Officer]

    licence officer[Licence Officer] -->|peak-load|> accounts clerk[Accounts Clerk]
    licence officer[Licence Officer] -->|peak-load|> accounts clerk[Accounts Clerk]
    licence officer[Licence Officer] -->|manual-handoffs|> accounts clerk[Accounts Clerk]

    licence officer[Licence Officer] -->|agents|> accounts clerk[Accounts Clerk]
    licence officer[Licence Officer] -->|agents|> shop owner[Shop Owner]

    accounts clerk[Accounts Clerk] -->|payment-limits|> shop owner[Shop Owner]
    accounts clerk[Accounts Clerk] -->|many-visits|> shop owner[Shop Owner]

    subgraph Accounts Clerk
        accounts clerk[Accounts Clerk]
    end

    subgraph Licence Officer
        licence officer[Licence Officer]
    end

    subgraph Shop Owner
        shop owner[Shop Owner]
    end

    gap -->|approval-wait|> licence officer[Licence Officer]
```

Table:

| Arrow | Note ID |
| --- | --- |
| many-visits | S1-01, A1-03 |
| payment-limits | S1-03, A1-02, O1-02 |
| manual-handoffs | S1-04, O1-04, A1-04 |
| unclear-requirements | S1-07, O1-03 |
| missing-documents | S1-04, O1-03 |
| peak-load | O1-01, O2-01 |
| unclear-fees | S1-06, O1-06 |
| agents | S1-05, O1-05 |
| approval-wait | - |

Note: The gap in the flowchart represents a stakeholder that was not interviewed (approval-wait).

