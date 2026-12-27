# Auditoria técnica — Purple PlayStation Hub

**Data:** 26/12/2026  
**Revisão feita por:** Próton (assistente)  
**Escopo:** leitura do site publicado e dos arquivos do repositório. Esta auditoria não representa um teste físico em celulares/TVs nem uma validação de gameplay WebGL em navegador.

## Resumo

O projeto já tem uma base de protótipo: interface de console/controle, servidor FastAPI com salas e WebSockets, catálogo pequeno, controles de toque e uma cena procedural em Three.js.

**Bloqueador de publicação:** GitHub Pages hospeda arquivos estáticos. Ele não executa o `server.py` (FastAPI), portanto as rotas `/api/*` e `/ws/*` não passam a existir só porque o repositório foi publicado no Pages. O backend precisa ser hospedado separadamente em um serviço que aceite HTTP e WebSockets, e o frontend precisa apontar para esse endereço.

**Outro bloqueador:** o HTML usa caminhos absolutos como `/static/game3d.js`. Em um GitHub Pages de projeto, publicado em `https://threepurple.github.io/purple-playstation-hub/`, esse caminho aponta para `https://threepurple.github.io/static/game3d.js`, fora da pasta do projeto. O carregamento do módulo 3D precisa usar o caminho-base correto ou uma configuração de URL de assets.

## O que o código já contém

- Backend FastAPI com criação de sala, código de seis caracteres, chave privada do anfitrião, QR Code e WebSocket.
- Limite de oito jogadores, validação básica de mensagens e eleição de novo anfitrião após desconexão.
- Catálogo com dois títulos marcados como disponíveis: OPERATION PURPLE e Purple Control Arena.
- Controle móvel com analógico virtual, botões A/B/X/Y/L1/R1, pressão simultânea e envio de comandos.
- Personalização de cor, opacidade, formato, tamanho e posição dos grupos do controle, salva em `localStorage`.
- Cena Three.js procedural com cenário de vila, casas, árvores e personagens simples.
- Testes automatizados de lógica de salas e fluxo WebSocket presentes na pasta `tests`.

## O que ainda não está implementado como jogo completo

- Não há campanha com fases e objetivos.
- Não há NPCs com IA.
- Não há sistema de classes, inventário ou progressão.
- Não há colisões e navegação de cenário completas.
- Não há interiores de casas jogáveis ou andares acessíveis.
- Não há cutscenes.
- Não há modelos humanoides finais com rig e animações GLTF.
- A animação de personagens é procedural e básica; os modelos são low-poly/blockout.
- Não há persistência de contas, progresso ou salas em banco de dados.
- O estado das salas fica na memória do processo do servidor e some quando ele reinicia.

## Limitações do controle atual

O editor atual cobre cor, opacidade, formato, tamanho e movimentação do direcional/conjunto de botões. Ainda faltam imagens da galeria como adesivos e fundos, posicionamento individual de cada botão, múltiplos perfis por jogo e sincronização de preferências entre dispositivos.

## Próximas correções recomendadas

1. Corrigir os caminhos dos assets para a subpasta do GitHub Pages.
2. Hospedar o FastAPI em um backend público com HTTPS/WSS e definir uma URL de backend configurável no frontend.
3. Testar criação de sala, entrada de dois celulares, comandos simultâneos e desconexão em dispositivos reais.
4. Só depois ampliar o editor de controle e a biblioteca.
5. Desenvolver OPERATION PURPLE como protótipo jogável pequeno: movimento, colisões, uma área de teste e objetivos simples.
6. Adicionar NPCs, classes, cutscenes e campanha somente após validar a base multiplayer.

## Nota sobre as alterações desta revisão

Nesta revisão, **a documentação foi atualizada** com este relatório e um link para ele no README. **Nenhum arquivo executável do jogo foi alterado**, para evitar mudanças arriscadas antes de corrigir os bloqueadores de publicação e validar o backend.
