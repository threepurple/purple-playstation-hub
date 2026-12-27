# Purple PlayStation Hub — Etapa 4 (protótipo 3D local cooperativo)

Inclui salas da Etapa 1, controles mobile/layout da Etapa 2, biblioteca da Etapa 3 e protótipo procedural 3D da Etapa 4.

## Requisitos

- Python 3.11+
- `pip install -r requirements.txt` — inclui FastAPI e `qrcode[pil]`
- Three.js r170, distribuído como módulo local; licença MIT copiada em `static/THREE-LICENSE.txt`.
- Um host público com HTTPS/WSS para acesso entre redes diferentes. Localmente, `http://localhost:8000` serve para testes na mesma máquina/rede; não é hospedagem pública.

## Executar localmente

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8000
```

Abra `http://localhost:8000`. O anfitrião recebe código e QR com o endereço de entrada desta instância. Controles entram pelo botão **Abrir controle** e informam o código.

## Protocolo

- `GET /api/games` lista títulos disponíveis; `POST /api/rooms` cria sala e emite chave do host. O host reivindica PLAYER 1 ao conectar.
- `WS /ws/{room_code}` recebe primeiro, em JSON: `{"type":"claim_host","name":"...","key":"host_key"}` para reivindicar o PLAYER 1 criado; os controles usam `{"type":"join","name":"..."}`.
- O `host_key` volta apenas na resposta de criação e é enviado no primeiro quadro WebSocket (não na URL). O servidor atribui 1 ao anfitrião autenticado e números livres de 1 a 8 aos controles.
- Mensagens WebSocket: `ping`, `input` (`buttons`, `x`, `y`, `yaw_delta`), `select_game`, `configure_game` (`move_speed`, `camera_mode`), `start_test`/`stop_test`. Só host seleciona/configura/inicia/para; servidor valida jogo e regras, limita posição e envia estado.
- WebSocket tem timeout de 35s sem mensagem (o cliente manda ping a cada 10s); disconnect/timeout removem jogadores. Se o host sair, servidor promove automaticamente o jogador conectado com menor número; se sala esvaziar, ela é removida.

## O que está implementado

- Etapa 3: biblioteca OPL-like lista `OPERATION PURPLE · Patrulha da Vila` e `Purple Control Arena`, ambos executáveis neste protótipo, com descrição/modos. Anfitrião escolhe antes de iniciar e pode configurar velocidade (12–48); servidor valida seleção e regra.

### Etapa 2: controles e teste de input

- Direcional analógico por Pointer Events: arrastar, movimento contínuo, soltura e cancelamento.
- A/B/X/Y/L1/R1 aceitam pressão simultânea e enviam estados de pressionado/solto por WebSocket.
- No console, o anfitrião inicia e encerra o teste Purple Control Arena; marcadores representam os jogadores e se movem sincronizados pelo servidor. Esses círculos não são modelos 3D finais.
- Editor de controles muda cor, opacidade, formato, tamanho e arrasta o direcional/conjunto de botões. Salvar layout usa localStorage neste navegador; restaurar apaga essa preferência local.

## Prévia visual e prints

- [Página local de prévia do split-screen](docs/preview-console.html): instancia a cena procedural com dados locais de exemplo, sem servidor de jogo. É uma prévia demonstrativa, não uma captura de tela real nem prova do funcionamento WebGL no dispositivo.
- [Print desktop do repositório](docs/screenshots/github-repo-desktop.png) e [print em viewport mobile do repositório](docs/screenshots/github-repo-mobile.png): capturas da página do projeto no GitHub, não do jogo em execução.
- Uma captura real do app com WebGL ainda depende de navegador gráfico disponível. Não usar os prints do GitHub como prova visual do gameplay.

## Etapa 4: protótipo procedural 3D

- Cena Three.js escrita para este projeto: vila modular de casas, ruas, árvores, caixas, postes e cerca; soldados low-poly originais no mesmo material/paleta, arma cenográfica própria e animação procedural de caminhada. Não usa assets licenciados de terceiros, nem personagens/armas/mapas de Medal of Honor.
- `OPERATION PURPLE · Patrulha da Vila` mostra 4 câmeras 3D em split-screen no console, sempre atribuídas a PLAYER 1–4; se algum deles estiver desconectado, o quadrante fica vazio; jogadores 5–8 não ocupam quadrantes. O console usa um único contexto WebGL com viewport/scissor por quadrante, em vez de quatro renderizadores separados; dimensões de caixa repetidas compartilham geometrias. A câmera pessoal deles só é exibida no respectivo celular. Celulares P1–P4 ficam apenas com os controles.
- O direcional virtual move relativo à orientação do personagem; uma área simples de arrastar “olhar” vira a câmera (sem segundo joystick). O giro é aplicado à câmera do celular e enviado ao servidor para alinhar o movimento e a direção.
- Adaptação: renderização limitada a ~30 FPS e pixel ratio reduzido; geometria low-poly e sem sombras dinâmicas. O split-screen agora compartilha um renderer no console; ainda precisa de medição em navegador/dispositivo físico.

## Limites explícitos

Não é ainda uma missão completa: sem colisões, NPCs, combate funcional, classes, objetivos, animações GLTF ou cutscenes. Construções e personagens são blocos low-poly procedurais, não modelos finais detalhados. Sem conta, banco, TLS ou hospedagem pública; estado das salas é volátil. Testado por integração/lógica no servidor, mas não em navegador WebGL nem celulares/TVs físicos. O smoke test não demonstra desempenho gráfico real; etapa 4 fica como protótipo de código até validar no navegador.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes automatizados verificam alocação, credencial do host, limite de 8, desconexão/eleição, QR, catálogo, seleção de jogo, validação de regras, estado de espectador 1–4 vs 5–8, input, movimento, validação do yaw e partida. Os testes não executam WebGL no navegador. O QR usa `PUBLIC_BASE_URL` quando definido; para instância local mostra origem local, e portanto só é utilizável por dispositivos que alcançam esse host.
