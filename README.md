# Purple PlayStation Hub — Etapa 2 (protótipo funcional de controles)

Inclui a base de salas reais da Etapa 1 e um campo de teste da Etapa 2: controles móveis por toque, comandos simultâneos, layout personalizável e marcadores de jogadores que se movem sincronizados pelo servidor.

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

- `POST /api/rooms` cria sala e emite uma chave de anfitrião. O host reivindica PLAYER 1 ao conectar.
- `WS /ws/{room_code}` recebe primeiro, em JSON: `{"type":"claim_host","name":"...","key":"host_key"}` para reivindicar o PLAYER 1 criado; os controles usam `{"type":"join","name":"..."}`.
- O `host_key` volta apenas na resposta de criação e é enviado no primeiro quadro WebSocket (não na URL). O servidor atribui 1 ao anfitrião autenticado e números livres de 1 a 8 aos controles.
- Mensagens WebSocket seguintes: `ping`, `input` (`buttons`, `x`, `y`), `start_test` e `stop_test`. Apenas o host pode iniciar/parar o campo de teste. O servidor valida entrada, limita velocidade/posição e transmite posições.
- WebSocket tem timeout de 35s sem mensagem (o cliente manda ping a cada 10s); disconnect/timeout removem jogadores. Se o host sair, servidor promove automaticamente o jogador conectado com menor número; se sala esvaziar, ela é removida.

## O que a Etapa 2 implementa

- Direcional analógico por Pointer Events: arrastar, movimento contínuo, soltura e cancelamento.
- A/B/X/Y/L1/R1 aceitam pressão simultânea e enviam estados de pressionado/solto por WebSocket.
- No console, o anfitrião inicia e encerra um campo de teste funcional; marcadores representam jogadores e se movem sincronizados pelo servidor. Esses círculos são apenas prova de controle remoto, não personagens/arte finais nem o jogo OPERATION PURPLE.
- Editor de controles muda cor, opacidade, formato, tamanho e arrasta o direcional/conjunto de botões. Salvar layout usa localStorage neste navegador; restaurar apaga essa preferência local.

## Limites explícitos

Sem conta/identidade persistente, banco de dados, TLS provisionado ou hospedagem. Estado das salas fica em memória e se perde quando o processo reinicia. O endereço precisa ser HTTPS/WSS público para juntar dispositivos em redes diferentes. Layouts só persistem neste navegador. O campo de teste não é biblioteca OPL nem jogo 3D, e não inclui física, colisões ou gameplay final. Próximas etapas dependem de hospedar e testar esta versão num host autorizado.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes automatizados verificam alocação, credencial de host, limite de 8, desconexão/eleição, QR, input, movimento sincronizado, início/fim do teste e limite de sala. O QR usa `PUBLIC_BASE_URL` quando definido; para instância local mostra origem local, e portanto só é utilizável por dispositivos que alcançam esse host.
