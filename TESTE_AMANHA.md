# Teste de campo — Purple PlayStation Hub

Este roteiro prepara o primeiro teste real em TV/computador + celulares na mesma rede Wi-Fi.

## Antes de começar

- Um computador Windows, Linux ou macOS para hospedar a sala.
- TV e celulares conectados ao mesmo Wi-Fi do computador.
- Python 3.11 ou superior instalado no computador.
- Baixe o repositório como ZIP e extraia a pasta inteira. Não abra só o `index.html`.

## Iniciar o servidor

### Windows
1. Abra a pasta extraída.
2. Dê dois cliques em `start-lan.bat`.
3. Aguarde a instalação das dependências.
4. Anote o endereço LAN exibido, no formato `http://192.168.x.x:8000`.
5. Se o Firewall do Windows perguntar, permita acesso em **rede privada**.

### Linux / macOS
No terminal, dentro da pasta:
```sh
chmod +x start-lan.sh
./start-lan.sh
```
Use o endereço LAN exibido no terminal.

## Ordem do teste

1. Abra o endereço LAN na TV/computador.
2. Toque em **Entrar como console** e aguarde o código da sala.
3. Em cada celular, abra exatamente o mesmo endereço LAN.
4. Toque em **Controle** e depois em **Procurar console e conectar**.
5. Confirme que cada aparelho aparece uma única vez na lista de jogadores.
6. No console, selecione **OPERATION PURPLE · Patrulha da Vila**.
7. Inicie o protótipo.
8. Teste o direcional, o arrasto de olhar e os botões em cada celular.
9. Confira a divisão de câmeras: P1–P4 no console; P5–P8 na tela do próprio celular.
10. Pare a partida e confirme que todos voltaram ao lobby.

## Checklist para registrar

- [ ] Console abre sem erro.
- [ ] Celular 1 entra como PLAYER 2.
- [ ] Um segundo celular entra como PLAYER 3.
- [ ] Movimento aparece no console sem atraso excessivo.
- [ ] Arrastar a área OLHAR gira a câmera e muda a direção do movimento.
- [ ] Pressionar dois botões ao mesmo tempo funciona.
- [ ] Desconectar e reconectar um celular não duplica o jogador.
- [ ] A partida pode ser encerrada e iniciada novamente.
- [ ] O teste funciona com a TV e os celulares no mesmo Wi-Fi.

## Se algo falhar

- **Celular não encontra a sala:** confirme que todos estão no mesmo Wi-Fi e que o endereço digitado é o IP LAN do computador, não `localhost`.
- **Página não abre no celular:** confira o IP mostrado no terminal e a permissão de rede privada no firewall.
- **Página abre, mas sala não conecta:** mantenha a janela do servidor aberta; recarregue a página nos aparelhos.
- **Tela 3D preta ou travando:** teste primeiro no navegador atualizado do computador; anote modelo do aparelho, navegador e em qual etapa ocorre.
- **Servidor fecha:** copie a mensagem final do terminal antes de reiniciar.

## Escopo honesto desta build

Esta entrega é um protótipo multiplayer LAN com lobby, controles móveis e cena 3D procedural. Ainda não é uma campanha completa: não há objetivos de missão, NPCs, colisões de cenário, salvamento de progresso ou modelos finais importados. O teste de campo serve para validar conexão, controles, câmeras e desempenho antes de expandir o jogo.

## Verificações automáticas

O workflow **Project checks** executa os testes de backend e a checagem de sintaxe dos módulos JavaScript a cada atualização. Uma execução aprovada não substitui o teste WebGL em aparelhos físicos.
