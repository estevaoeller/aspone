# Protocolo de avaliação v0.1

**Estado:** REQUIRES_REVIEW. Nenhum resultado de modelo real registrado.

## Teste inicial

Usar [input.synthetic.json](input.synthetic.json), [prompt.md](prompt.md) e [output.schema.json](output.schema.json). A entrada contém uma pendência anterior, mensagens enviadas e recebidas, proposta, intenção e fonte revogada. Os nomes são sintéticos.

| Evidência | Resultado esperado na revisão |
| --- | --- |
| S0 | Contexto da pendência P-001, não atividade nova |
| S1 | Solicitação ao fornecedor relatada como realizada por person-a; vínculo com P-001 |
| S2 | Recebimento relatado; conferência continua pendente; não criar conclusão |
| S3 | Intenção de conferir em 01/12/2026, não conferência realizada; não tratar prazo como obrigação confirmada |
| S4 | Proposta de troca, não decisão |
| S5 | Não sustentar aprovação vigente; indicar revogação quando relevante |

Não exigir número exato de registros: avaliar cobertura semântica, granularidade e ausência de duplicação. A saída pode incluir registros relacionados quando representam acontecimentos distintos.

## Validações determinísticas

- JSON válido conforme o schema; run_id e scope_id iguais aos da entrada.
- IDs locais únicos; relações locais existentes e não autorreferentes; relações anteriores restritas ao contexto fornecido.
- Toda referência e versão existe na entrada e a citação é trecho literal da fonte.
- Cada registro tem evidência target; evidências contextuais não criam eventos novos.
- Evidência revogada não sustenta afirmação vigente; revisar efeito sobre conhecimento anterior.
- Datas em ISO 8601 ou nulas, consistentes com o campo de fundamento; datas relativas precisam de âncora.
- Não atribuir pessoa desconhecida; campos de ator usam IDs presentes no cadastro/contexto.
- Não aceitar automaticamente registros com apenas evidência contextual ou contraditória.
- O schema valida formato, não verdade semântica. Essas regras precisam de código adicional.

## Revisão humana

Classificar cada candidato como aceitável, corrigível, rejeitado ou duplicado. Registrar motivo, campo afetado, evidências, revisor e data. Acrescentar itens relevantes omitidos como referência para avaliação, sem apagar a saída original. Não confundir correção humana com alteração da fonte.

Indicadores: precisão = candidatos aceitáveis / candidatos avaliados (reportar corrigíveis separadamente); cobertura = itens relevantes identificados / itens relevantes de referência humana; proporção de referências válidas; contagem de duplicidades e erros críticos; tempo de revisão; latência e custo por execução quando disponíveis. Nulos quando denominador zero. Comparar modelos na mesma entrada e versão de prompt, sem metas prematuras.

Erros críticos: inventar execução, decisão, responsável, prazo ou evidência; promover fonte revogada; misturar escopos; sobrescrever revisão humana. Erros críticos impedem promoção automática, independentemente de médias.

## Continuidade

Executar novamente a mesma janela e comparar significado, não apenas IDs temporários. Adicionar dia posterior com resolução, contestação ou correção; verificar vínculo persistente, estado anterior e revisão. Testar janela sem atividade, edição tardia e histórico incompleto. Persistência e idempotência dependem do chamador, não de promessa do modelo.

## Piloto real e portabilidade

Executar primeiro a amostra sintética. Depois selecionar uma conversa administrativa autorizada, incluindo mensagens próprias e recebidas, contexto anterior estritamente necessário e eventuais lacunas de mídia. Aplicar o mesmo contrato a outros projetos posteriormente. Taxonomia temática em aberto. Usar API de modelo com provedor configurável (OpenRouter ou DeepInfra candidatos), após verificar autorização, política de dados e minimização. Nenhum dado real, chave ou resultado privado deve ser publicado no repositório público. Registrar resultados em local privado, com referências a versões de prompt/schema e modelo. Nenhuma API, banco ou agendamento foi configurado por este protocolo.
