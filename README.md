# Purple PlayStation Hub — Etapa 4 (protótipo 3D local cooperativo)

Inclui salas da Etapa 1, controles mobile/layout da Etapa 2, biblioteca da Etapa 3 e protótipo procedural 3D da Etapa 4.

## Requisitos

- Navegador atualizado na TV e nos celulares, com internet.
- O site é publicado pelo GitHub Pages. As salas usam PeerJS para sinalização e WebRTC para conexão direta entre a TV anfitriã e os celulares.
- Nenhum computador, Python, FastAPI ou serviço Render precisa ficar ligado.
- PeerJS 1.5.4 é carregado pelo navegador; a conexão usa STUN/TURN para tentar atravessar diferentes redes. A disponibilidade depende das redes e dos serviços públicos de sinalização/relay.

## Como jogar sem PC

1. Na TV, abra https://threepurple.github.io/purple-playstation-hub/ e toque em **Entrar como console**.
2. A TV cria a sala e mostra um código de seis caracteres e um QR/link.
3. Em cada celular, abra o mesmo site, escolha **Controle**, digite o código ou abra o QR.
4. A TV permanece aberta como anfitriã durante a partida. Se ela fechar a página, a sala termina.

As salas são hospedadas pela própria TV. O PeerJS faz a descoberta inicial e o WebRTC transporta os dados entre os navegadores. A conexão pode falhar em redes que bloqueiam WebRTC ou TURN; nesse caso, tente outra rede.

## Protocolo multiplayer

- PeerJS cria um identificador pph-<código> para a TV anfitriã; os controles conectam a esse identificador.
- A TV mantém o estado da sala e distribui snapshots aos controles. O código da sala é usado no link/QR.
- Mensagens de controle incluem input, select_game, configure_game, start_test e stop_test.
- Até oito jogadores são atribuídos pela TV. Fechar a página anfitriã encerra a sala.
- O backend FastAPI permanece no repositório para desenvolvimento/testes antigos, mas não é necessário para o modo público PeerJS.

## O que está implementado

- Etapa 3: biblioteca OPL-like lista `OPERATION PURPLE · Patrulha da Vila` e `Purple Control Arena`, ambos executáveis neste protótipo, com descrição/modos. Anfitrião escolhe antes de iniciar e pode configurar velocidade (12–48); servidor valida seleção e regra.

### Etapa 2: controles e teste de input

- Direcional analógico por Pointer Events: arrastar, movimento contínuo, soltura e cancelamento.
- A/B/X/Y/L1/R1 aceitam pressão simultânea e enviam estados de pressionado/solto por WebSocket.
- No console, o anfitrião inicia e encerra o teste Purple Control Arena; marcadores representam os jogadores e se movem sincronizados pelo servidor. Esses círculos não são modelos 3D finais.
- Editor de controles muda cor, opacidade, formato, tamanho e arrasta o direcional/conjunto de botões. Salvar layout usa localStorage neste navegador; restaurar apaga essa preferência local.

## Ferramenta de produção 3D

- [Abrir showroom de modelos](https://threepurple.github.io/purple-playstation-hub/showroom.html): carregue arquivos GLB/GLTF autocontidos, gire a câmera, compare dimensões, quantidade de meshes, triângulos, vértices e clipes de animação. O showroom é isolado do jogo e não altera os arquivos carregados.
- Para o servidor local, abra `http://IP-DO-COMPUTADOR:8000/showroom.html`.
- GLB é o formato recomendado. GLTF só funciona aqui quando buffers e texturas estão incorporados em data URI; arquivos GLTF que dependem de arquivos externos ainda não são suportados pelo seletor.

## Prévia visual e prints

- [Prévia pública do split-screen](https://threepurple.github.io/purple-playstation-hub/preview.html): instancia a cena procedural com dados locais de exemplo, sem servidor de jogo. É demonstração, não partida online.
- [Print desktop do repositório](docs/screenshots/github-repo-desktop.png) e [print em viewport mobile do repositório](docs/screenshots/github-repo-mobile.png): capturas da página do GitHub, não do jogo.
- O módulo Three.js e o código da cena respondem publicamente, mas o serviço de captura não renderizou o canvas WebGL. Ainda não há print real validado do gameplay; não tratar os prints do GitHub como prova visual.

## Etapa 4: protótipo procedural 3D

- Cena Three.js escrita para este projeto: vila modular de casas, ruas, árvores, caixas, postes e cerca; soldados low-poly originais no mesmo material/paleta, arma cenográfica própria e animação procedural de caminhada. Não usa assets licenciados de terceiros, nem personagens/armas/mapas de Medal of Honor.
- `OPERATION PURPLE · Patrulha da Vila` mostra 4 câmeras 3D em split-screen no console, sempre atribuídas a PLAYER 1–4; se algum deles estiver desconectado, o quadrante fica vazio; jogadores 5–8 não ocupam quadrantes. O console usa um único contexto WebGL com viewport/scissor por quadrante, em vez de quatro renderizadores separados; dimensões de caixa repetidas compartilham geometrias. A câmera pessoal deles só é exibida no respectivo celular. Celulares P1–P4 ficam apenas com os controles.
- O direcional virtual move relativo à orientação do personagem; uma área simples de arrastar “olhar” vira a câmera (sem segundo joystick). O giro é aplicado à câmera do celular e enviado ao servidor para alinhar o movimento e a direção.
- Adaptação: renderização limitada a ~30 FPS e pixel ratio reduzido; geometria low-poly e sem sombras dinâmicas. O split-screen agora compartilha um renderer no console; ainda precisa de medição em navegador/dispositivo físico.

## Limites explícitos

Não é ainda uma missão completa: sem colisões, NPCs, combate funcional, classes, objetivos, animações GLTF ou cutscenes. Construções e personagens são blocos low-poly procedurais, não modelos finais detalhados. Sem banco de dados, TLS próprio ou backend persistente; estado das salas é volátil. Testado por lógica e HTTP, mas não por renderização WebGL interativa nem em celulares/TVs físicos. A Etapa 4 segue como protótipo de código até validação gráfica real.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes automatizados verificam alocação, credencial do host, limite de 8, desconexão/eleição, QR, catálogo, seleção de jogo, validação de regras, estado de espectador 1–4 vs 5–8, input, movimento, validação do yaw e partida. Os testes não executam WebGL no navegador. O QR usa `PUBLIC_BASE_URL` quando definido; para instância local mostra origem local, e portanto só é utilizável por dispositivos que alcançam esse host.

## Primeiro teste de campo

Siga o roteiro [TESTE_AMANHA.md](TESTE_AMANHA.md) para iniciar o servidor LAN e validar console, celulares, movimento, câmeras e reconexão em aparelhos reais.
