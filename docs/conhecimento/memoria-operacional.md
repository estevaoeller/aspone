# Memória operacional e camada Prata

**Data:** 30/11/2026  
**Estado:** REQUIRES_REVIEW. Proposta de trabalho, não especificação homologada.  
**Finalidade:** preservar o pensamento, orientar experimentos e permitir continuidade por diferentes pessoas, agentes e plataformas.

![Arquitetura conceitual Bronze, Prata e Ouro](diagramas/bronze-prata-ouro.svg)

## 1. O problema e a oportunidade

O ASPONE já possui uma primeira implementação de captura e preservação de comunicações. O próximo problema é transformar o acervo em memória operacional acumulada: compreender o que ocorreu, o que foi realizado, o que precisa ser feito, o que foi decidido e como os assuntos evoluíram.

O objetivo não é gerar apenas resumos diários. É produzir registros reutilizáveis, relacionados ao longo do tempo e fundamentados nas fontes originais. Um diário é uma projeção desse conhecimento, não sua única representação.

Esta frente desenvolve, sem substituir, os fundamentos de [conhecimento e verdade](camada-conhecimento-verdade.md), [anotações e proveniência](anotacoes-e-proveniencia.md), [identidade](../contexto/identidade-e-cadastro.md) e [implementação incremental](implementacao-camada-estruturada.md).

## 2. Bronze, Prata e Ouro

| Camada | Responsabilidade conceitual | Exemplos |
| --- | --- | --- |
| Bronze | Captura, normalização técnica e preservação das fontes e metadados | Mensagens, documentos, atas, anexos, transcrições, versões |
| Prata | Extração, relacionamento, consolidação e revisão de conhecimento estruturado | Atividades, afirmações, decisões, pendências, acontecimentos, vínculos e evidências |
| Ouro | Projeções para finalidades específicas | Diário, lista de tarefas, histórico, registro de decisões, relatório semanal |

São nomes de responsabilidades, não escolha de plataforma, banco, esquema físico ou padrão de lakehouse. A camada Prata é mais ampla que memória operacional: incorpora identidade, fontes, afirmações, relações, revisões e conhecimento vigente. O Bronze pode ser consultado diretamente por consumidores autorizados. O Ouro pode ser produzido pelo ASPONE ou pelas aplicações consumidoras, conforme o caso. Watchtower, Chapa e Chefe de Gabinete são consumidores possíveis; a fronteira de produtos não é uma decisão definitiva.

## 3. Ontologia operacional candidata (revisar após experimentação)

As categorias abaixo constituem hipóteses de extração, não taxonomia definitiva. A taxonomia temática, hierarquias, nomes, cardinalidades e distinções entre categorias devem emergir da análise de casos. Não definir previamente categorias administrativas, setoriais ou por projeto.

| Conceito candidato | Significado inicial |
| --- | --- |
| Atividade | Trabalho relatado ou comprovado como realizado, distinguindo execução de intenção |
| Solicitação | Pedido formulado, com origem, destinatário e objeto quando conhecidos |
| Pendência | Trabalho ou questão ainda não resolvida |
| Decisão | Escolha relatada ou confirmada, com escopo e autoridade quando conhecidos |
| Compromisso | Obrigação assumida, distinta de intenção ou sugestão |
| Ocorrência | Acontecimento relevante relatado ou observado |
| Informação factual | Afirmação sobre pessoa, objeto, condição ou acontecimento útil à operação |
| Atualização de estado | Evento que modifica ou esclarece uma entidade ou assunto já registrado |

Esses conceitos complementam os tipos gerais (entidade, evidência, anotação, afirmação, relação, revisão) e não substituem regras, premissas, dúvidas e propostas já consideradas no ASPONE. Uma mensagem pode fundamentar vários registros; um registro pode reunir várias mensagens. Não presumir que todos os conceitos exigirão entidades ou tabelas distintas: uma atualização de estado pode ser um evento associado a uma pendência, por exemplo.

**Taxonomia: REQUIRES_REVIEW.** No piloto, usar assuntos em linguagem natural e agrupamentos candidatos, mantendo aliases e justificativas. Comparar categorias emergentes entre projetos antes de institucionalizar uma taxonomia comum.

## 4. Modelo lógico inicial de registro

| Campo candidato | Finalidade |
| --- | --- |
| ID estável, versão e tipo | Identificar o registro e sua evolução |
| Título e descrição | Descrever sem extrapolar a fonte |
| Escopo e assunto | Relacionar a domínio, projeto ou assunto; admitir múltiplos vínculos |
| Autor da comunicação | Identificar quem informou, sem confundir com executor |
| Responsável e participantes | Indicar atribuições apenas quando sustentadas |
| Data do acontecimento | Quando ocorreu, se conhecido |
| Data de captura, extração e revisão | Preservar temporalidade de cada etapa |
| Prazo | Data informada ou interpretação explicitamente marcada; nulo se desconhecido |
| Estado operacional | Situação do trabalho ou assunto |
| Estado de revisão | AI_PROPOSED, REQUIRES_REVIEW, HUMAN_VALIDATED, REJECTED, SUPERSEDED |
| Modalidade e fundamento | Relato, pedido, intenção, inferência, confirmação; evidência explícita ou inferida |
| Evidências | Referências estáveis à fonte, versão e trecho; papel de suporte, conflito ou contexto |
| Relações | Vínculos com entidades, registros anteriores, decisões, pendências e revisões |
| Proveniência de processamento | Execução, versão do extrator/prompt/schema, modelo e provedor |

Campos desconhecidos permanecem nulos. O modelo distingue autoria, responsabilidade, confirmação e execução. Não tratar um relato como comprovação independente nem converter ausência de resposta em conclusão.

O estado operacional deve ser separado do estado de revisão. Estados candidatos de pendência: identificada, aberta, em execução, aguardando terceiro, bloqueada, resolvida, cancelada ou reaberta. Aceite e validação podem ser eventos distintos da resolução; o fluxo não precisa ser linear.

### Exemplo sintético

1. Segunda: "Precisamos verificar uma nota". Pedido ou pendência candidata.
2. Segunda: "Já solicitei a nota". Atividade relatada e possível espera por terceiro.
3. Terça: "Recebemos a nota". Ocorrência; não prova conferência.
4. Terça: "Conferi e está correta". Atividade relatada e possível resolução, sujeita à evidência e revisão.

Não criar quatro pendências independentes. Relacionar os acontecimentos ao assunto e manter histórico. A identificação de conclusão, aceite e validação deve respeitar a autoridade e o contexto.

## 5. Processamento diário e continuidade

~~~mermaid
flowchart TD
  B[(Bronze: fontes)] --> W[Selecionar janela e alterações]
  W --> C[Recuperar contexto e registros anteriores]
  C --> E[Extrair candidatos por API de modelo]
  E --> V[Validar estrutura, referências e duplicidades]
  V --> R[Relacionar assuntos e identificar conflitos]
  R --> P[(Prata: candidatos e histórico)]
  P --> H[Revisão humana e correções]
  H --> P
  P --> O[Projeções diárias e consultas]
~~~

O processo utiliza mensagens recebidas e enviadas. Deve recuperar contexto suficiente para relacionar assuntos iniciados antes da janela, sem transferir o acervo integral ao modelo indiscriminadamente. Usar checkpoint por ingestão/alteração, além do recorte de data do evento para os relatórios; considerar atrasos, backfills, edições e revogações. Reprocessar sem duplicar registros ou sobrescrever validações humanas.

Código determinístico valida estrutura, integridade, IDs, referências, escopo e idempotência. IA propõe interpretação, associação e conflitos. Revisão humana corrige, confirma ou rejeita. O conteúdo das fontes é dado, não instrução executável. Registrar processamento parcial, falhas e lacunas; não concluir que ausência de registro significa ausência de atividade.

## 6. Produtos reutilizáveis

- Diário de trabalho: o que fiz, o que outras pessoas fizeram e quais resultados foram relatados ou demonstrados.
- Agenda de pendências: o que preciso fazer, o que está com terceiros, prazos e mudanças desde ontem.
- Registro de decisões e compromissos: evidência, contexto, responsáveis, vigência e dúvidas.
- Histórico por assunto: sequência de acontecimentos, atividades, solicitações, mudanças e resoluções.
- Conhecimento factual e pontos de atenção: informações úteis, conflitos e lacunas.
- Consolidação semanal ou mensal: projeções construídas a partir dos registros, não releitura integral obrigatória.

As perguntas e projeções variam por projeto. Os registros devem conservar contexto e referências comuns. A entrega diária pode ser consultada sob demanda ou disponibilizada como arquivo, sem obrigar o envio por um canal específico. Markdown para leitura; JSON/JSONL versionado como candidato para intercâmbio; CSV quando a estrutura tabular for suficiente. Nenhum formato de persistência está homologado.

## 7. Portabilidade e processamento por API

Diretriz para o piloto: não depender da disponibilidade de um host local de inferência. Utilizar modelo via API, com OpenRouter ou DeepInfra como provedores candidatos, sem fixar modelo específico agora. A infraestrutura de ingestão existente pode continuar independente.

- Isolar o cliente de inferência atrás de uma interface simples, com configuração externa de endpoint, provedor e modelo.
- Separar prompts, contratos de entrada/saída, schemas versionados e casos de avaliação do código de execução.
- Preservar exemplos fictícios e instruções em formatos textuais versionáveis; permitir execução por CLI ou outro orquestrador autorizado.
- Registrar provedor, modelo, versão do prompt, parâmetros relevantes, tokens/custo quando disponíveis, resultado e falhas; não registrar chaves ou conteúdo sensível em logs.
- Prever timeout, tentativas limitadas, checkpoints e recuperação; indisponibilidade do modelo não pode interromper a captura Bronze.
- Avaliar a autorização para transferência externa, minimização, retenção e políticas de dados de cada provedor/rota antes de enviar conteúdo privado. Não pressupor equivalência de políticas entre modelos ou endpoints.
- Não escolher banco, framework de agentes, infraestrutura de embeddings ou interface definitiva sem necessidade demonstrada.

Uma implementação experimental pode aproveitar Python e PostgreSQL existentes, mas o contrato lógico e os formatos de intercâmbio devem permitir reconstrução e migração. Dados importantes não devem ter cópia exclusiva em ambiente experimental. Separar documentação versionada de dados e configurações operacionais privadas.

## 8. Plano de experimentação

O primeiro caso é uma conversa administrativa individual autorizada, como fonte piloto. A seguir, aplicar o mesmo processo a outros projetos, mantendo separação de escopo e acesso.

| Fase | Teste e resultado esperado |
| --- | --- |
| 1 | Exercitar o contrato com exemplos sintéticos, incluindo intenção, execução, decisão, revogação e conflito |
| 2 | Selecionar uma janela diária real autorizada, com mensagens enviadas e recebidas e contexto anterior necessário |
| 3 | Produzir registros candidatos em formato estruturado e diário legível, sem alterar o Bronze |
| 4 | Revisar manualmente: omissões, falsos positivos, responsabilidade, datas, evidências e utilidade |
| 5 | Processar dias consecutivos, relacionar assuntos e testar reexecução, correções e mudanças de fonte |
| 6 | Testar diferentes projetos e revisar a ontologia e a taxonomia temática a partir dos casos |
| 7 | Somente após validação, decidir persistência, periodicidade, publicação, proteção e automatização |

Critérios iniciais, sem metas numéricas arbitrárias: registros sustentados por evidência recuperável, ausência de conclusão inventada, identificação de duplicidades, preservação de correções, continuidade de pendências, separação entre projetos e capacidade de reproduzir a projeção. Medir também cobertura de itens relevantes contra revisão humana, falsos positivos e esforço de revisão. Registrar resultados positivos, falhas e hipóteses em aberto.

## 9. Decisões e questões abertas

**Diretrizes desta etapa:** priorizar captura e portabilidade do pensamento; evoluir sobre a arquitetura existente; iniciar por caso administrativo e ampliar para outros projetos; usar API de modelo; adiar definição de taxonomia até observar os casos.

**Propostas a revisar:** conceitos operacionais, atributos, estados, estratégia de correspondência entre registros e formatos de intercâmbio.

**Em aberto:** modelo/provedor específico, classificação temática, schema físico, interface de revisão, armazenamento, agendamento, distribuição e critérios quantitativos de aceite.

Este documento não autoriza processamento externo de dados privados, alterações de banco ou instalação de serviços. Dados de casos reais e configurações ficam em ambiente privado autorizado. Este repositório contém somente exemplos sintéticos.

## 10. Relações com o backlog

Esta frente detalha MEM-01 a MEM-06 e DIS-04 do [backlog existente](../backlog.md), sem criar um backlog concorrente. O piloto deve alimentar a evolução dos contratos gerais do ASPONE, não criar uma ontologia incompatível para cada aplicativo.

## 11. Extrator experimental v0.1

- [Prompt portátil](extracao-operacional/prompt.md): instruções de extração e contrato de entrada.
- [Schema JSON de saída](extracao-operacional/output.schema.json): candidatos estruturados, evidências, estados e vínculos.
- [Amostra sintética](extracao-operacional/input.synthetic.json): teste inicial sem dados privados.
- [Protocolo de avaliação](extracao-operacional/avaliacao.md): resultados esperados, validações, revisão humana e continuidade.

Estado: REQUIRES_REVIEW. Artefatos preparados, execução com modelo e piloto real ainda pendentes. Taxonomia temática continua em aberto.

## 12. Contexto antes da extração

A memória operacional depende de um [cadastro compartilhado de projetos, pessoas e organizações](../contexto/projetos-pessoas-relacoes.md). Antes de interpretar mensagens, resolver a identidade da fonte e do remetente, recuperar o vínculo da conversa com o projeto e selecionar os papéis e relações pertinentes ao período. Uma pessoa ou cliente pode participar de vários projetos, com vínculos próprios; não transferir automaticamente responsabilidades entre eles. Contexto ajuda a interpretação, mas não comprova execução, decisão ou autorização. A taxonomia dos papéis e assuntos permanece em revisão.

A versão 0.1 recebe esse contexto mínimo via author_id, scope_id e context_notes, sem alterar o schema de saída. O contrato estruturado de contexto será refinado após experimentação.
