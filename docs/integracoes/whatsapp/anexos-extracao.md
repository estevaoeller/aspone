# Anexos, extração e busca textual

**Estado:** incremento observado em execução e testado em laboratório em 15–16/12/2026. Não é arquitetura definitiva nem implantação limpa integralmente validada. [Código](../../../modules/whatsapp/README.md).

## Fluxo e responsabilidades

```mermaid
flowchart LR
  W[WAHA] --> I[Ingest]
  I --> DB[(PostgreSQL)]
  DB --> A[Attachment Worker]
  W --> A
  A --> F[Originais]
  A --> DB
  F --> E[Extraction Worker]
  E --> DB
  DB --> S[Busca textual]
  S --> C[Consumidores autorizados]
```

O Attachment Worker recupera arquivos elegíveis pela API GET do WAHA e arquiva fora do cache. O Extraction Worker lê os originais em volume somente leitura e registra resultados no banco. Processamento local, sem transmissão de arquivos a serviços externos. Extração não equivale a interpretação, validação humana ou conhecimento consolidado.

## Identidade e persistência

- Mensagem: chave composta `session, message_id`. Anexo: FK para a mensagem e unicidade de `session, message_id, attachment_index`; worker atual usa índice zero.
- Acervo: caminho relativo `AAAA/MM/{images,audio,documents}/<hash-da-identidade>.<ext>`; hash do nome é distinto do hash do conteúdo.
- SHA-256 do conteúdo, tamanho, nome quando disponível, MIME, status, tentativas, data e erro.
- Extração: `extracted_text`, status, método, versão, hash da fonte, data, notas e erro. Mantém resultado corrente, não histórico de versões de extração.
- Mensagens revogadas são excluídas da view e busca; arquivos já arquivados não são automaticamente apagados. Retenção e permissões pendentes.

## Métodos e limites

| Formato | Método | Limite |
| --- | --- | --- |
| PDF | Poppler, OCR por página quando necessário | 100 páginas e 12 páginas OCR por documento |
| Imagens | Tesseract por+eng | Não interpreta imagens; WebP animado pode falhar |
| DOCX, XLSX, XLSM, PPTX | XML do pacote Office | Não interpreta objetos incorporados, não recalcula fórmulas nem preserva formatação |
| Texto simples | Decodificação local | Não executa HTML ou código |
| Áudio | audio_pending | Transcrição pendente |
| Outros | unsupported | Não executados |

Limite de 1 milhão de caracteres, limites de XML, timeout e recursos. Imagens sem texto recebem no_text; extração parcial recebe partial. OCR deve ser conferido em valores financeiros e decisões.

## Operação

Aplicar [attachments.sql](../../../modules/whatsapp/ingest/attachments.sql) após as tabelas do coletor; depois [extraction.sql](../../../modules/whatsapp/ingest/extraction.sql). O [Compose de referência](../../../modules/whatsapp/compose.workers.example.yaml) requer configuração local, PostgreSQL e WAHA existentes, rede interna, chave em arquivo, data inicial explícita e acervo persistente. Construir primeiro a imagem-base do ingest; construir depois a imagem do extrator. Não versionar configuração privada, credenciais, arquivos de sessão, documentos ou banco.

Limites iniciais: 100 MiB por anexo, reserva de 5 GiB em disco, consulta a cada 30 s, até cinco tentativas com espera crescente. Extrator limitado a 1 CPU e 768 MiB, processamento sequencial. Selecionar origens e lotes autorizados; não baixar todo o histórico automaticamente. Cache WAHA não é o acervo permanente.

```sql
SELECT status, count(*) FROM attachments GROUP BY status;
SELECT extraction_status, extraction_method, count(*)
FROM attachments WHERE status = 'archived' GROUP BY 1, 2;
SELECT * FROM search_watchtower('termo de busca', NULL, 50);
```

`search_watchtower` consulta mensagens e textos extraídos com Full-Text Search em português, índices GIN, recortes e referências. Segundo argumento restringe a conversa quando informado. Permissões SQL existentes se aplicam; não há isolamento por usuário/conversa implementado. Não expor diretamente a usuários sem governança.

## Evidências e pendências

Verificados em laboratório: aquisição automática de novos anexos, recuperação histórica seletiva, hashes de originais, leitura de PDF, imagens, planilhas e apresentação e busca conjunta. Parte do histórico falhou por timeout; houve imagens sem texto e falha de WebP. DOCX e texto simples têm suporte ainda sem amostra verificada. Não há teste integral a partir do repositório público.

Pendentes: WebP, qualidade de OCR, histórico/reprocessamento, testes sintéticos, transcrição local, interpretação visual, segmentação, embeddings e busca híbrida, monitoramento, backup integrado e política de acesso/retenção. Backup externo adiado pelo responsável. Ver [backlog](../../backlog.md).

## Referência de evolução: Document Ingestion

Consultar obrigatoriamente o acervo de experiências do projeto Document Ingestion antes de alterar a extração. Rotas candidatas, a validar: diagnóstico por página (incluindo texto vetorizado e qualidade da camada textual), conversão estruturada de PDF, fallback seletivo para tabelas e imagens, auditoria por página e estrutura, visão local para figuras. Manter a extração rápida atual como baseline enquanto se avalia a reutilização do motor central por um contrato de processamento independente. Não presumir que conversão em Markdown, OCR e descrição visual sejam equivalentes. Preservar o método, a versão, a fonte e os limites de cada resultado. Contribuir de volta com achados e testes anonimizados. Não copiar código de referência privado para este repositório público sem autorização específica.
