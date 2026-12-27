# Auditoria técnica — Purple PlayStation Hub

**Data:** 26/12/2026  
**Revisão feita por:** Próton (assistente)  
**Escopo:** leitura do site publicado e dos arquivos do repositório. Esta auditoria não representa um teste físico em celulares/TVs nem uma validação de gameplay WebGL em navegador.

## Resumo

O projeto já tem uma base de protótipo: interface de console/controle, servidor FastAPI com salas e WebSockets, catálogo pequeno, controles de toque e uma cena procedural em Three.js.

**Limitação do GitHub Pages:** ele hospeda arquivos estáticos e não executa o `server.py` (FastAPI), portanto as rotas `/api/*` e `/ws/*` não passam a existir só porque o repositório foi publicado no Pages. Isso não significa que seja necessário pagar por um servidor: para o uso pretendido dentro de casa, o backend pode rodar localmente em um computador da rede Wi-Fi.

**Outro bloqueador:** o HTML usa caminhos absolutos como `/static/game3d.js`. Em um GitHub Pages de projeto, publicado em `https://threepurple.github.io/purple-playstation-hub/`, esse caminho aponta para `https://threepurple.github.io/static/game3d.js`, fora da pasta do projeto. O carregamento do módulo 3D precisa usar o caminho-base correto ou uma configuração de URL de assets.

## Arquitetura de conexão: LAN local, sem servidor pago

**O projeto não precisa de servidor pago nem de hospedagem na nuvem para partidas dentro da mesma casa.** O modo recomendado é LAN: um computador ligado à TV (ou outro computador da casa) executa o FastAPI como servidor local; TV/computador e celulares conectam-se ao mesmo roteador Wi-Fi.

Nesse cenário:
- O computador anfitrião executa o servidor e serve também a página do console/controle.
- O servidor deve escutar na rede local, por exemplo com `--host 0.0.0.0`.
- Nos outros aparelhos, abrir o endereço LAN do computador anfitrião, por exemplo `http://192.168.1.50:8000` (IP ilustrativo; usar o IP real).
- O QR Code/link de convite deve usar esse endereço LAN acessível, nunca `localhost` para os celulares.
- Não é necessário contratar VPS, domínio ou serviço cloud para jogar dentro da mesma rede Wi-Fi.
- O computador anfitrião precisa permanecer ligado e o firewall deve permitir conexões na porta escolhida.

**Importante sobre o GitHub Pages:** ele pode continuar servindo uma página pública de apresentação, mas não executa o FastAPI. Para a experiência LAN mais simples e confiável, servir frontend e backend juntos pelo FastAPI local, na mesma origem. Uma página HTTPS do GitHub Pages tentando chamar uma API HTTP privada da rede local pode ser bloqueada por regras de conteúdo misto ou acesso à rede privada dos navegadores; não assumir que o Pages público funcionará como frontend do servidor LAN sem configuração/testes adicionais.

Hospedagem pública só é necessária se o objetivo mudar para conectar pessoas que estejam fora da casa ou em redes diferentes. Isso é opcional e não faz parte do requisito atual.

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
2. Preparar o modo LAN: executar FastAPI em um computador da casa, servir frontend e backend na mesma origem e gerar QR/link com o IP local do anfitrião. Não exigir servidor pago.
3. Testar criação de sala, entrada de dois celulares, comandos simultâneos e desconexão em dispositivos reais.
4. Só depois ampliar o editor de controle e a biblioteca.
5. Desenvolver OPERATION PURPLE como protótipo jogável pequeno: movimento, colisões, uma área de teste e objetivos simples.
6. Adicionar NPCs, classes, cutscenes e campanha somente após validar a base multiplayer.

## Nota sobre as alterações desta revisão

Nesta revisão, **a documentação foi atualizada** para esclarecer que o modo principal é LAN local e não exige servidor pago. **Nenhum arquivo executável do jogo foi alterado**, para evitar mudanças arriscadas antes de validar o fluxo LAN.
