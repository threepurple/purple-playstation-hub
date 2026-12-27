# Purple PlayStation Hub — Etapa 1

Salas reais de multiplayer web: abrir sala, código curto, QR para entrar, até 8 jogadores totais incluindo o anfitrião, atribuição de números, WebSocket e remoção ao desconectar.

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

- `POST /api/rooms` cria sala e conecta o host por WebSocket.
- `WS /ws/{room_code}` recebe primeiro, em JSON: `{"type":"claim_host","name":"...","key":"host_key"}` para reivindicar o PLAYER 1 criado; os controles usam `{"type":"join","name":"..."}`.
- O `host_key` volta apenas na resposta de criação e é enviado no primeiro quadro WebSocket (não na URL). O servidor atribui 1 ao anfitrião autenticado e números livres de 1 a 8 aos controles.
- Mensagens WebSocket seguintes aceitas: `ping` e `input` (`buttons`, `x`, `y`). O estado input é enviado aos demais jogadores. Esta etapa não inicia jogos, não aceita configuração nem transferência manual de host.
- O servidor é autoritativo para membros, host, limite, pontuação inicial e configuração. Só host atual pode começar/encerrar/pausar/transferir. Transferir mantém a sala e troca autoridade.
- WebSocket tem timeout de 35s sem mensagem (o cliente manda ping a cada 10s); disconnect/timeout removem jogadores. Se o host sair, servidor promove automaticamente o jogador conectado com menor número; se sala esvaziar, ela é removida.

## Limites explícitos da Etapa 1

Sem conta/identidade persistente, banco de dados, TLS provisionado ou hospedagem. Estado das salas fica em memória e se perde quando o processo reinicia. O endereço precisa ser HTTPS/WSS público para juntar dispositivos em redes diferentes. Não há jogos na biblioteca nem gameplay. Próximas etapas só depois de testar esta etapa num host aprovado.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes automatizados verificam alocação, credencial de host, limite de 8, desconexão/eleição, QR e troca de input WebSocket. O QR usa `PUBLIC_BASE_URL` quando definido; para instância local mostra origem local, e portanto só é utilizável por dispositivos que alcançam esse host.
