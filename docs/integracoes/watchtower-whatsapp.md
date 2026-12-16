# Integração WhatsApp — ASPONE / Watchtower

Primeira implementação concreta de aquisição de fontes. A stack experimental recebe eventos WAHA, mantém PostgreSQL e produz duas projeções Markdown: uma interna, com identidade técnica, e outra destinada à consulta autorizada.

```mermaid
flowchart LR
    A[WhatsApp] --> B[WAHA / GOWS]
    B --> C[Webhook ingest]
    H[Histórico local GOWS] --> BF[Backfill em lotes]
    BF --> DB[(PostgreSQL)]
    C --> DB
    B --> N[Sincronização de nomes]
    N --> DB
    DB --> AW[Attachment Worker]
    B --> AW
    AW --> FS[Acervo de originais]
    AW --> DB
    FS --> EW[Extraction Worker]
    EW --> DB
    DB --> FTS[Busca textual]
    DB --> MD[Markdown interno]
    DB --> P[Publicador seletivo]
    P --> RC[rclone]
    RC --> S[SharePoint]
    S -.-> U[Aplicações consumidoras]
```

## Escopo validado em laboratório

Recepção contínua, armazenamento de eventos, deduplicação, edições e revogações, projeção diária, seleção de grupos, publicação manual verificada e piloto de recuperação histórica. Não se presume histórico completo. O agendamento de publicação, a proteção recorrente comprovada e a generalização do backfill ainda são pendências da implantação examinada em 14/11/2026.

## Documentação do módulo

- [Implantação técnica](whatsapp/implantacao.md)
- [Modelo de dados e proveniência](whatsapp/dados.md)
- [Anexos, extração e busca textual](whatsapp/anexos-extracao.md)
- [Publicação e consumo no SharePoint](whatsapp/sharepoint.md)
- [Operação, backup e restauração](whatsapp/operacao.md)
- [Código e inventário de scripts](../../modules/whatsapp/README.md)

## Relações

- [Arquitetura](../arquitetura.md)
- [Wiki](../README.md)

## Incremento de 15–16/12/2026

Workers independentes arquivam anexos elegíveis via API GET, preservam originais e vinculam arquivos às mensagens. Extração local PDF, OCR, XLSX e PPTX e busca textual conjunta em PostgreSQL testadas em laboratório. Recuperação histórica seletiva apresentou timeouts; áudio, interpretação semântica, busca vetorial, governança de acesso e backup recorrente permanecem pendentes. Ver [detalhamento](whatsapp/anexos-extracao.md).
