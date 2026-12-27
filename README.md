# Purple PlayStation Hub — Etapas 1–3 (biblioteca e campo multiplayer de teste)

Inclui salas reais da Etapa 1, controles móveis por toque e layout personalizável da Etapa 2, e biblioteca de títulos executáveis com seleção/regras da Etapa 3.

## Requisitos

- Python 3.11+
- `pip install -r requirements.txt`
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

- `GET /api/games` lista títulos e declara disponibilidade; `POST /api/rooms` cria sala e emite uma chave de anfitrião. O host reivindica PLAYER 1 ao conectar.
- `WS /ws/{room_code}` recebe primeiro, em JSON: `{"type":"claim_host","name":"...","key":"host_key"}` para reivindicar o PLAYER 1 criado; os controles usam `{"type":"join","name":"..."}`.
- O `host_key` volta apenas na resposta de criação e é enviado no primeiro quadro WebSocket (não na URL). O servidor atribui 1 ao anfitrião autenticado e números livres de 1 a 8 aos controles.
- Mensagens WebSocket seguintes: `ping`, `input` (`buttons`, `x`, `y`), `select_game`, `configure_game` (`move_speed`), `start_test` e `stop_test`. Só host pode selecionar/configurar/iniciar/parar. O servidor valida jogo, regras, jogadores conectados, limita movimento/posição e transmite estado.
- WebSocket tem timeout de 35s sem mensagem (o cliente manda ping a cada 10s); disconnect/timeout removem jogadores. Se o host sair, servidor promove automaticamente o jogador conectado com menor número; se sala esvaziar, ela é removida.

## O que está implementado

- Etapa 3: biblioteca OPL-like responsiva lista exclusivamente `Purple Control Arena`, com arte original, gênero, descrição, multiplayer e suporte até 8. O anfitrião seleciona o título antes de iniciar e altera a velocidade (12–48); o servidor rejeita seleção inválida, configuração fora do intervalo e partida sem título. Estado do jogo e regra sincronizados na sala.

### Etapa 2: controles

- Direcional analógico por Pointer Events: arrastar, movimento contínuo, soltura e cancelamento.
- A/B/X/Y/L1/R1 aceitam pressão simultânea e enviam estados de pressionado/solto por WebSocket.
- No console, o anfitrião inicia e encerra um campo de teste funcional; marcadores representam jogadores e se movem sincronizados pelo servidor. Esses círculos são apenas prova de controle remoto, não personagens/arte finais nem o jogo OPERATION PURPLE.
- Editor de controles muda cor, opacidade, formato, tamanho e arrasta o direcional/conjunto de botões. Salvar layout usa localStorage neste navegador; restaurar apaga essa preferência local.

## Limites explícitos

Sem conta/identidade persistente, banco de dados, TLS provisionado ou hospedagem. Estado das salas fica em memória e se perde quando o processo reinicia. O endereço precisa ser HTTPS/WSS público para juntar dispositivos em redes diferentes. Layouts só persistem neste navegador. `Purple Control Arena` é um campo de teste multiplayer 2D; não é OPERATION PURPLE, nem jogo 3D, campanha, colisões ou gameplay final. Nenhum jogo futuro é marcado como disponível até existir executável verificável. Próximo: Etapa 4, protótipo 3D independente.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes automatizados verificam alocação, credencial de host, limite de 8, desconexão/eleição, QR, lista de jogos, seleção, validação de regras, rejeição de início sem jogo, input, movimento sincronizado e início/fim do teste. O QR usa `PUBLIC_BASE_URL` quando definido; para instância local mostra origem local, e portanto só é utilizável por dispositivos que alcançam esse host.
