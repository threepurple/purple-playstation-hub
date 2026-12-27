# Purple PlayStation Hub — Etapa 4 (protótipo 3D local cooperativo)

Inclui salas da Etapa 1, controles mobile/layout da Etapa 2, biblioteca da Etapa 3 e protótipo procedural 3D da Etapa 4.

## Requisitos

- Python 3.11+
- `pip install -r requirements.txt` — inclui FastAPI e `qrcode[pil]`
- Three.js r170 e GLTFLoader/BufferGeometryUtils r170, distribuídos localmente; licença MIT em `static/THREE-LICENSE.txt`.
- Showroom de modelos: abra `showroom.html` no GitHub Pages ou `/showroom.html` no servidor LAN. Aceita GLB e GLTF autocontido (com recursos em data URI), mede dimensões/malhas/triângulos e compara vários modelos. Os arquivos são lidos no navegador e não enviados ao servidor.
- Para jogar em casa: um computador na mesma rede Wi‑Fi da TV e dos celulares; não exige servidor pago. O GitHub Pages público é só estático e não mantém salas multiplayer.
- Para amigos em redes diferentes seria preciso implantar um backend público; isso é opcional e não foi configurado.

## Jogar em casa pela rede Wi‑Fi

1. No computador ligado à TV, instale Python 3 e execute `start-lan.bat` (Windows) ou `sh start-lan.sh` (Linux/macOS). Eles instalam as dependências necessárias e iniciam o FastAPI; mantenha o terminal aberto.
2. O terminal informa o endereço local do computador, por exemplo `http://192.168.1.50:8000`. Se o firewall perguntar, permita conexões na rede privada.
3. Abra **esse mesmo endereço local** na TV/computador e em todos os celulares, todos no mesmo Wi‑Fi. Não use `localhost` nos celulares. No console, toque **Entrar como console**. Nos celulares, toque **Controle**; eles buscam a sala automaticamente.
4. Se a busca não encontrar a sala, recarregue a página pelo endereço local. QR/link na tela do console são uma alternativa direta.

O GitHub Pages serve a página pública e a prévia 3D, mas não executa `server.py`, `/api/*` ou `/ws/*`.

## Hospedar para jogar pela internet

O arquivo `render.yaml` define um web service **Free** no Render para servir junto a página, API e WebSockets. Importe o repositório no Render como Blueprint e confirme o plano Free antes de criar. Depois do deploy, abra a URL `onrender.com` atribuída no navegador da TV: **Entrar como console** cria a sala e mostra QR; escanear com o celular abre direto o controle. O QR usa o mesmo domínio do serviço.

Plano gratuito pode dormir após 15 minutos sem tráfego de entrada e levar cerca de um minuto para acordar; Render informa limite de 750 horas Free por workspace ao mês, e o estado das salas é volátil: reinício/desligamento encerra as partidas. Sem adicionar meio de pagamento, exceder limite de banda suspende o serviço em vez de cobrar, segundo a documentação do Render. É um modo de teste/hobby, não disponibilidade garantida.

Para LAN sem internet, use os inicializadores locais e o endereço Wi-Fi do computador anfitrião descritos acima.

## Protocolo

- `GET /api/games` lista títulos disponíveis; `POST /api/rooms` cria sala e emite chave do host. `GET /api/rooms/active` retorna sala em jogo primeiro e, senão, sala lobby com vaga; celular acha o console sem redigitar código. O host reivindica PLAYER 1 ao conectar.
- `WS /ws/{room_code}` recebe primeiro, em JSON: `{"type":"claim_host","name":"...","key":"host_key"}` para reivindicar o PLAYER 1 criado; os controles usam `{"type":"join","name":"..."}`.
- O `host_key` volta apenas na resposta de criação e é enviado no primeiro quadro WebSocket (não na URL). O servidor atribui 1 ao anfitrião autenticado e números livres de 1 a 8 aos controles.
- Mensagens WebSocket: `ping`, `input` (`buttons`, `x`, `y`, `yaw_delta`), `select_game`, `configure_game` (`move_speed`, `camera_mode`), `start_test`/`stop_test`. Só host seleciona/configura/inicia/para; servidor valida jogo e regras, limita posição e envia estado.
- WebSocket tem timeout de 35s sem mensagem (o cliente manda ping a cada 10s); disconnect/timeout removem jogadores. Link de convite e QR continuam aceitando `?mode=controller&room=...` como entrada direta. Se o host sair, servidor promove automaticamente o jogador conectado com menor número; se sala esvaziar, ela é removida.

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
