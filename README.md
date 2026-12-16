
# ASPONE
### Acervo Sistematizado de Pesquisas, Ocorrências, Notas e Eventos

O **ASPONE** é um projeto de desenvolvimento de uma infraestrutura de conhecimento destinada a reunir, organizar, preservar, relacionar e recuperar informações provenientes de diferentes fontes.

Documentos, e-mails, mensagens, atas, transcrições, pesquisas e anotações ficam dispersos em arquivos armazenados em diversas pastas, grupos do Teams e outros aplicativos. Encontrar um documento antigo nem sempre é simples. Mais difícil ainda pode ser reconstruir seu histórico: quando e de quem recebemos determinado arquivo, em que contexto ele foi enviado, para qual finalidade, o que foi solicitado, quando encaminhamos uma resposta e o que efetivamente foi entregue. Também é trabalhoso recuperar o contexto de uma decisão, identificar o que mudou entre versões de um documento, localizar discussões relacionadas ou compreender como determinado entendimento foi construído ao longo do tempo.

O projeto contempla duas capacidades complementares:

**Acervo documental:** localizar, consultar, compreender e comparar documentos e informações, inclusive históricos, preservando suas fontes originais.

**Memória de conhecimento:** construir e manter conhecimento acumulado sobre assuntos, projetos, acontecimentos, decisões, premissas, responsabilidades e pendências, relacionando informações de diferentes fontes.

Um dos princípios centrais é que o conhecimento não seja estático. Informações poderão ser complementadas, corrigidas, atualizadas ou contraditas, preservando o histórico das alterações e permitindo identificar o que mudou, quando, por quem e por qual motivo.

A inteligência artificial poderá auxiliar na ingestão, classificação, interpretação, organização e recuperação dessas informações. O sistema deverá, entretanto, distinguir o conteúdo das fontes originais, as inferências produzidas pela IA e as interpretações ou validações humanas.

A infraestrutura será concebida para funcionar independentemente das aplicações que utilizem seu conteúdo. Poderá alimentar sistemas de busca inteligente (RAG), agentes de IA, ferramentas de acompanhamento de atividades e assistentes pessoais, como **Watchtower, Chapa e Chefe de Gabinete**, além de outras aplicações que venham a ser desenvolvidas.

O ASPONE ainda está em fase de concepção. A arquitetura e as tecnologias serão definidas progressivamente, por meio de pesquisas, experimentos e avaliação de soluções existentes, priorizando simplicidade, modularidade, rastreabilidade e confiabilidade.

**O objetivo é transformar informações dispersas em conhecimento organizado, contextualizado, recuperável e reutilizável.**

## Documentação e navegação

A documentação é mantida no próprio repositório, como Wiki versionada. O README acima preserva a concepção original.

- [Mapa da documentação](docs/README.md)
- [Wiki de trabalho e estudos conceituais](_wiki/INDEX.md) — referências públicas sobre OKF, memória, proveniência e revisão do conhecimento.
- [Camada de Conhecimento e Verdade dos Projetos](docs/conhecimento/camada-conhecimento-verdade.md) — definição, três camadas e responsabilidades do ASPONE.
- [To-do list do ASPONE](docs/backlog.md)
- [Finalidade, benefícios e aplicações](docs/negocio.md)
- [Arquitetura e responsabilidades](docs/arquitetura.md)
- [Primeira integração: WhatsApp](docs/integracoes/watchtower-whatsapp.md)
- [Anexos, extração e busca textual](docs/integracoes/whatsapp/anexos-extracao.md)
- [Código do coletor experimental](modules/whatsapp/README.md)

**Estado:** primeira integração validada em laboratório, incluindo arquivamento de anexos, extração local e busca textual conjunta (16/12/2026); as demais fontes e aplicações consumidoras ainda não constituem uma plataforma integrada. A documentação de implantação específica, credenciais e dados reais não fazem parte deste repositório público.
