# Cadastro de projetos, pessoas e relações de contexto

**Data:** 30/11/2026  
**Estado:** REQUIRES_REVIEW. Modelo conceitual para experimentação, não cadastro implantado.

![Contexto compartilhado: identidades e vínculos por projeto](diagramas/contexto-projetos.svg)

## 1. Por que o contexto precisa existir antes da interpretação

Um conjunto de mensagens permite saber o que foi escrito, mas não necessariamente em qual projeto, em nome de qual organização ou com qual responsabilidade. Um telefone identifica uma referência de comunicação, não um papel no projeto. Um nome de grupo pode ser abreviado, mudar ou abranger vários assuntos.

O ASPONE precisa de uma camada compartilhada de contexto que permita responder: de que trabalho se trata? Quem são as pessoas? Qual a relação de cada pessoa e organização com o projeto? Qual era seu papel no momento da comunicação? Que evidência sustenta essa relação?

Essa camada serve tanto à extração de memória operacional quanto a atas, e-mails, documentos, RAG e agentes. Nenhuma aplicação precisa reconstruir um cadastro próprio. O [cadastro de identidade existente](identidade-e-cadastro.md) fornece os princípios gerais; este documento detalha sua aplicação a projetos.

## 2. Identidade global, papel contextual

Uma pessoa é cadastrada uma vez no universo autorizado. Pode participar de vários projetos, com responsabilidades diferentes. Uma organização também é cadastrada uma vez e pode ser cliente em um projeto, parceira em outro e integrar um consórcio em um terceiro.

O projeto possui identidade independente de seu cliente, contrato, equipe, grupo de WhatsApp ou nome. A relação pessoa-projeto tem identidade própria e deve ser única para esse par dentro do escopo autorizado; múltiplos papéis e períodos são registrados como atribuições e histórico dessa mesma participação, não como duplicação da pessoa. O mesmo princípio aplica-se ao vínculo organização-projeto. A unicidade é conceitual, sujeita à resolução de duplicidades e separação de cadastros por domínio de autorização.

| Entidade ou vínculo | Pergunta que responde |
| --- | --- |
| Projeto | Qual objeto de trabalho acompanhamos? |
| Pessoa | Quem é essa pessoa, independentemente do projeto? |
| Organização | Qual instituição ou empresa é essa? |
| Participação pessoa-projeto | Qual a relação dessa pessoa com este projeto? |
| Atribuição de papel | O que faz, em que escopo, por qual período? |
| Vínculo organização-projeto | Qual a relação institucional com este projeto? |
| Consórcio e composição | Quais organizações compõem este arranjo, em qual período? |
| Afiliação pessoa-organização | A qual organização a pessoa pertence ou pertenceu? |
| Conversa | Qual canal ou contexto de comunicação é este? |
| Vínculo conversa-projeto | A quais projetos a conversa se refere e com que fundamento? |
| Identificador externo | Como reconhecer a mesma entidade em cada sistema? |

Os papéis exemplificados adiante não constituem taxonomia homologada. Descobrir a terminologia nos casos e revisar.

## 3. Modelo relacional conceitual

~~~mermaid
erDiagram
  PESSOA ||--o{ PARTICIPACAO : integra
  PROJETO ||--o{ PARTICIPACAO : possui
  PARTICIPACAO ||--o{ ATRIBUICAO : detalha
  ORGANIZACAO ||--o{ VINCULO_INSTITUCIONAL : participa
  PROJETO ||--o{ VINCULO_INSTITUCIONAL : possui
  VINCULO_INSTITUCIONAL ||--o{ PAPEL_INSTITUCIONAL : detalha
  PESSOA ||--o{ AFILIACAO : possui
  ORGANIZACAO ||--o{ AFILIACAO : recebe
  ORGANIZACAO ||--o{ COMPOSICAO : integra
  CONSORCIO ||--o{ COMPOSICAO : possui
  CONSORCIO ||--o{ VINCULO_CONSORCIO : atua
  PROJETO ||--o{ VINCULO_CONSORCIO : possui
  PROJETO ||--o{ VINCULO_FONTE : contextualiza
  CONVERSA ||--o{ VINCULO_FONTE : origina
  CONVERSA ||--o{ MENSAGEM : contem
  PESSOA ||--o{ IDENTIFICADOR : reconhecida_por
  IDENTIFICADOR |o--o{ MENSAGEM : autoria_candidata
~~~

O desenho é lógico. Não implica criar todas essas tabelas agora. Um consórcio pode exigir identidade jurídica própria, ou ser um arranjo registrado separadamente; não presumir a forma jurídica. O contrato continua entidade distinta: um contrato pode abranger mais de um projeto e ter alterações ao longo do tempo. A participação de uma organização em um consórcio não comprova por si sua responsabilidade em cada atividade.

## 4. O que significa uma relação única

Exemplo inteiramente fictício:

| Pessoa | Projeto | Participação | Atribuições |
| --- | --- | --- | --- |
| Ana | Projeto Alfa | PAR-01 | Coordenação, revisão técnica |
| Ana | Projeto Beta | PAR-02 | Especialista |
| Bruno | Projeto Alfa | PAR-03 | Modelagem |
| Bruno | Projeto Beta | PAR-04 | Revisão |

Ana continua sendo a mesma entidade. PAR-01 e PAR-02 são relações distintas. Se Ana deixar de coordenar Alfa, encerra-se a vigência da atribuição de coordenação, preservando o histórico; não se cria outra Ana nem se apaga a participação.

O cliente Município X pode contratar Alfa e Beta. São dois vínculos institucionais, não dois municípios. Os parceiros Empresa Y e Empresa Z podem integrar o Consórcio C em Alfa; Empresa Y pode atuar isoladamente em Beta. Afiliação da pessoa à Empresa Y e seu papel no Projeto Alfa são fatos distintos.

## 5. Identidade nas mensagens

~~~mermaid
flowchart LR
  M[Mensagem original] --> N[Namespace e ID do remetente]
  N --> A[Consulta a aliases e identificadores]
  A --> Q{Identidade resolvida?}
  Q -->|Sim| P[Pessoa ou conta identificada]
  Q -->|Ambigua| R[Revisao ou pergunta]
  Q -->|Nao| U[Autor desconhecido]
  P --> V[Participacao no projeto e vigencia]
  C[Conversa e vinculos de projeto] --> V
  V --> X[Contexto para extracao]
  R --> X
  U --> X
~~~

WhatsApp pode fornecer identificadores de contato, telefone, nome de exibição, identificadores LID, identificadores de grupo e metadados da conta/sessão. Preservar a chave original e seu namespace. Não presumir que LID seja telefone, que um nome de exibição seja nome civil, ou que toda conta represente uma pessoa individual. Contas institucionais ou compartilhadas podem ter autoria humana desconhecida.

O cadastro deve admitir mais de um identificador para uma entidade e histórico de alteração, reutilização ou contestação de números. Correspondência por nome ou telefone é uma hipótese quando insuficientemente sustentada; revisão humana pode confirmar ou desfazer vínculos. A autoria da mensagem original não é reescrita. Resolver referências é diferente de determinar quem executou uma tarefa.

Para mensagens próprias, identificar a conta de origem e a pessoa apenas quando a correspondência estiver conhecida. Para grupos, distinguir identidade da conversa, participantes e remetente efetivo. Participar do grupo não prova participação no projeto; mencionar alguém não prova sua atribuição.

## 6. Cadastro mínimo e relações com as fontes

| Registro | Campos candidatos |
| --- | --- |
| Projeto | ID, nome, aliases, descrição/escopo, situação, referências e período |
| Pessoa | ID, nome, aliases, referências autorizadas e revisão |
| Organização | ID, nome, aliases, identificadores externos quando pertinentes |
| Participação | ID, projeto, pessoa, vigência, status, evidências |
| Atribuição | participação, papel em linguagem natural, escopo, vigência, evidência e revisão |
| Vínculo institucional | projeto, organização, papel contextual, vigência, evidências; múltiplos papéis admitidos |
| Consórcio | ID, nome, composição, referências e vigência |
| Conversa | ID interno, sistema, conta/sessão, identificador original e aliases |
| Vínculo de fonte | projeto, conversa ou outra fonte, escopo, método, vigência e evidências |
| Identificador externo | entidade, namespace, valor original, validade, fonte, método e revisão |

A conversa pode ter um vínculo principal confirmado com um projeto, ou vários vínculos. Não aplicar automaticamente todos os projetos associados a toda mensagem. Registrar escopo mais fino quando necessário, inclusive assunto, trecho e período. Se uma conversa administrativa não corresponder a um projeto delimitado, tratá-la como contexto operacional ou rotina, sem inventar projeto. A escolha do enquadramento do piloto é uma decisão de revisão.

Permissões são independentes do cadastro. Um vínculo entre pessoa e projeto não autoriza acesso a mensagens privadas; um cadastro compartilhado é lógico e pode ser federado ou segregado. A resolução de identidade respeita limites entre domínios. Não exportar telefones ou dados pessoais desnecessários para APIs.

## 7. Como o contexto alimenta a camada Prata

Antes da extração diária, resolver os identificadores da fonte, selecionar o escopo autorizado e recuperar apenas os projetos, participantes, organizações e papéis pertinentes ao período. Produzir um pacote de contexto mínimo, com IDs estáveis, rótulos e status de confirmação, sem transferir o cadastro completo.

A extração pode propor novas pessoas, relações ou correções, mas não deve promover automaticamente a hipótese ao cadastro. O modelo recebe a distinção entre relação validada e candidata. Uma responsabilidade registrada não prova execução nem autoridade para uma decisão específica. Uma declaração da fonte continua exigindo evidência própria.

A versão 0.1 do extrator já admite IDs de autoria, escopo e notas de contexto. O pacote estruturado em [exemplo sintético](contexto-projetos.synthetic.json) é candidato a evolução do contrato, não mudança incompatível silenciosa. Inicialmente o chamador pode projetar o contexto selecionado para context_notes e preencher author_id com identidade resolvida ou nulo. Não duplicar identidades nem atribuir automaticamente pessoas a partir do texto.

## 8. Como desenvolver e aprender com os casos

1. Selecionar a conversa administrativa piloto e verificar se corresponde a projeto, rotina ou domínio de operação.
2. Identificar a conta, o contato, os aliases e os vínculos conhecidos; manter desconhecidos explícitos.
3. Criar cadastro privado mínimo, revisar com a pessoa responsável e processar uma janela de mensagens.
4. Identificar novas relações sugeridas durante a extração e encaminhá-las à revisão.
5. Testar segundo projeto com pessoas, clientes ou parceiros em comum; verificar que os IDs são reutilizados e os papéis não se confundem.
6. Revisar taxonomia, granularidade e representação com os casos; só então escolher implementação física e automação.

Critérios: mesma pessoa reconhecida em projetos diferentes; papel de um projeto não transferido ao outro; cliente reutilizado sem duplicar projeto; composição de consórcio preservada; remetente ambíguo permanece desconhecido; mudança de papel não apaga histórico; grupo com múltiplos projetos não mistura registros; cadastro e dados privados não vazam para consumidores sem autorização.

**Portabilidade:** manter conceitos, contratos e exemplos em Markdown e JSON versionados. O banco, a interface de edição e o mecanismo de distribuição são escolhas posteriores. Inferência por API, sem dependência de host local. Taxonomia de temas, papéis e relações permanece REQUIRES_REVIEW.

## 9. Relações

- [Identidade persistente e cadastro compartilhado](identidade-e-cadastro.md)
- [Contexto compartilhado](README.md)
- [Memória operacional e camada Prata](../conhecimento/memoria-operacional.md)
- [Extrator v0.1](../conhecimento/extracao-operacional/prompt.md)
- [Backlog](../backlog.md): CTX-01, CTX-02, CTX-05, MEM-01, MEM-04 e MEM-05.

Este documento registra o pensamento e as hipóteses, sem criar cadastro real, alterar banco ou configurar processamento. Exemplos são fictícios, pois o repositório é público.
