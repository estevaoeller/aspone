# Consolidação, correções e conhecimento vigente

**Estado:** proposta de processo, 14/11/2026. Não é especificação definitiva nem mecanismo já implementado.

## Definição conceitual e orientação de leitura

O artigo **[Camada de Conhecimento e Verdade dos Projetos](camada-conhecimento-verdade.md)** explicita a diferença entre **armazenar informações, recuperar informações e manter conhecimento**, apresenta as três responsabilidades (ingestão e preservação, organização/manutenção do conhecimento, consumo) e relaciona esta proposta de processo aos estudos de [fonte e afirmação](../../_wiki/conceitos/fonte-afirmacao-conhecimento.md), [W3C PROV](../../_wiki/referencias/w3c-prov.md) e [histórico bitemporal](../../_wiki/referencias/historico-bitemporal.md). É uma definição em discussão, não implantação concluída.

## Problema

Acumular fontes não basta. O usuário precisa saber o que está valendo, por que está valendo, em qual escopo, quem confirmou, quais questões continuam abertas e quais entendimentos foram substituídos. Uma reunião, e-mail ou anotação pode conter uma proposta, uma dúvida ou uma decisão; isso não é determinado apenas pela existência do texto.

## Separação das camadas

1. Evidência original: documento, mensagem, ata ou transcrição, com origem e versão.
2. Extração/interpretação: informação identificada por IA ou pessoa, com referência à evidência e grau de revisão.
3. Conhecimento validado: registro autorizado de entendimento, regra, premissa, decisão ou pendência, com escopo e histórico.
4. Projeção de consulta: síntese ou arquivo derivado do conhecimento, distribuído aos consumidores autorizados.

## Tipos e estados candidatos

| Tipo | Sentido |
| --- | --- |
| Decisão | Escolha registrada, com autoridade e escopo identificáveis |
| Regra | Critério aplicável sob condições definidas |
| Premissa | Hipótese adotada para análise ou trabalho |
| Pendência | Questão ou ação não resolvida, com responsável quando conhecido |
| Anotação | Observação ou registro de interpretação, não necessariamente validado |
| Dúvida/proposta | Questão ou alternativa em discussão |

Estados propostos: extraído, em revisão, validado, substituído, rejeitado, contestado e retirado. Vigência temporal e escopo devem ser atributos próprios, não simples consequência de ser o documento mais recente. A transição para validado depende de autoridade e evidência; substituições podem ser parciais. Estes estados serão refinados com casos de uso.

## Correção de anotação

```mermaid
flowchart LR
  A[Registro existente] --> C[Proposta de correção]
  E[Evidência] --> C
  C --> R[Revisão autorizada]
  R -->|Aceita| N[Nova versão]
  R -->|Rejeita ou contesta| H[Registro da revisão]
  A --> H
  N --> P[Projeção atualizada]
  H --> P
```

Registrar quem propôs e validou, quando, o motivo, o registro afetado, a evidência, a alteração e a vigência. Preservar o anterior e a relação de substituição; não editar silenciosamente a fonte. Uma correção deve poder ser corrigida. A interface desejada deve permitir registrar e revisar correções sem depender de edição manual de arquivos Markdown. A forma de armazenamento permanece em aberto.

## Artefatos de consolidação a estudar

- Decisões: registro, autoridade, contexto, alternativas e evidências.
- Regras e premissas vigentes: aplicabilidade, versão, exceções e vínculos.
- Pendências e responsabilidades: situação, ação, responsável e prazo quando conhecido.
- Síntese de projeto ou assunto: visão derivada, datada e com referências.
- Histórico de mudanças: o que mudou, por quem, por que e quando.
- Conflitos e dúvidas: divergências identificadas e ainda não resolvidas.

Não presumir um arquivo único como fonte canônica. Avaliar formato e local: arquivos de consulta no SharePoint, armazenamento estruturado interno, ou combinação, conforme acesso, versionamento e rastreabilidade. A fonte original continua preservada; as projeções devem ser reconstruíveis. Não criar diretórios reais ou políticas de autoridade nesta fase.

## Questões de processo

Quem pode declarar uma decisão vigente? Como registrar divergência entre reunião, e-mail e documento oficial? Como tratar decisão revogada ou parcialmente alterada? Como indicar que uma fonte foi corrigida ou deixou de estar acessível? Como evitar que consumidores reutilizem informação substituída? Quais artefatos são consultados e onde? Validar com exemplos fictícios e, depois, casos autorizados.

## Referências conceituais

As definições transversais de [proveniência, verificação, validade temporal, histórico, versionamento, rastreabilidade e auditabilidade](../../_wiki/referencias/conceitos-fundamentais-confianca-conhecimento.md) estão reunidas na wiki de trabalho. O [estudo sobre OKF](../../_wiki/referencias/okf-open-knowledge-format.md) descreve uma alternativa de representação, não uma arquitetura adotada. Estes textos não substituem a proposta de processo deste documento.

## Relações

- [Arquitetura](../arquitetura.md)
- [Contexto compartilhado](../contexto/README.md)
- [Alimentação](../alimentacao/README.md)
- [Backlog](../backlog.md)

## Aprofundamento da camada estruturada (25/11/2026)

- [Identidade e cadastro](../contexto/identidade-e-cadastro.md)
- [Anotações e proveniência](anotacoes-e-proveniencia.md)
- [Implementação incremental](implementacao-camada-estruturada.md)

Propostas `REQUIRES_REVIEW`, sem escolha física ou implantação.

## Memória operacional e camada Prata (30/11/2026)

- [Memória operacional e camada Prata](memoria-operacional.md): ontologia candidata, registro estruturado, processamento diário, projeções, portabilidade e plano de experimentação. Taxonomia temática a revisar após os casos; inferência por API, sem dependência de host local. Estado: `REQUIRES_REVIEW`.
