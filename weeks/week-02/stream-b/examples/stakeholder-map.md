# Stakeholder map (sample)

> **Fictional example.** Invented for teaching.

[← Examples](README.md)

This map shows who takes part in trade licence renewal and how they connect.
GitHub draws the diagram automatically from the `mermaid` code block.
In VS Code, open the Markdown preview to see it (see the [setup guides](../setup/macos.md#5-preview-markdown-and-mermaid-in-vs-code)).

## Who is involved, and how

```mermaid
flowchart LR
    subgraph Citizens
        SO[Shop owner<br/>S1]
        AG[Agent<br/>'man outside']
    end
    subgraph CityCorp[City corporation]
        WO[Ward office]
        LS[Licence section<br/>O1]
        SG[Signing officer<br/>not yet interviewed]
    end
    subgraph Bank
        BB[Bank booth<br/>A1]
    end

    SO -- "asks for paper" --> WO
    WO -- "files by hand, twice a week" --> LS
    SO -- "submits file" --> LS
    LS -- "demand note" --> SO
    SO -- "pays cash before 1 PM" --> BB
    BB -- "daily list, next morning" --> LS
    LS -- "prepared file" --> SG
    SG -- "signed licence" --> SO
    SO -. "pays a fee" .-> AG
    AG -. "submits on behalf" .-> LS

    classDef gap stroke-dasharray: 5 5;
    class SG gap;
```

Dashed node: a stakeholder we have not interviewed yet.
Dotted arrows: an informal path (not part of the official process).

## Power and interest

A second view helps the team decide who to keep close.
It uses a Mermaid quadrant chart.

```mermaid
quadrantChart
    title Power and interest (our first guess)
    x-axis Low interest --> High interest
    y-axis Low power --> High power
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    Signing officer: [0.45, 0.85]
    Licence section: [0.75, 0.6]
    Shop owners: [0.9, 0.25]
    Bank: [0.3, 0.55]
    Ward office: [0.4, 0.35]
    Agents: [0.65, 0.15]
```

The positions are our guesses after three interviews.
Mark them as guesses until the mentor confirms them.
