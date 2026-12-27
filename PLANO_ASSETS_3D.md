# Plano de assets 3D — Purple PlayStation Hub

> Estado: pesquisa inicial concluída; nenhum modelo foi importado para o jogo ainda.

## Objetivo

Adotar uma direção visual consistente para personagens, cenários, construções, veículos e objetos de ambiente, priorizando arquivos leves para Three.js/WebGL e licença clara.

## Resultado da pesquisa

### Candidato principal: Seahill Studio

- Catálogo anunciado com mais de 1.000 assets gratuitos sob CC0.
- Coleções com paleta compartilhada, atlas de textura e encaixe modular em grade de 1 metro.
- Exportação GLB e FBX.
- O autor declara otimização para mobile e WebGL.
- As coleções têm linguagem visual coesa entre si.

Fonte: https://seahill.studio/

**Limitação importante:** a direção visual atual é fantasia estilizada. Não é um pacote histórico pronto para uma campanha ambientada na Segunda Guerra. Pode servir para protótipos ou para um jogo com identidade visual reinterpretada, mas não deve ser misturado sem critério com os modelos atuais.

### Alternativa: Quaternius

- Vários kits low-poly gratuitos com licença CC0 indicada nas páginas dos pacotes.
- Há coleções de personagens, cidades, natureza, veículos e objetos.
- Os formatos variam por pacote; alguns oferecem glTF, outros exigem conversão.
- A consistência é boa dentro de cada kit, mas não se deve presumir que todos os kits tenham exatamente a mesma escala, materiais ou proporções.

Fontes:
- https://quaternius.com/
- https://github.com/TMHSDigital/Free-Game-Dev-Assets/blob/main/catalog/3d/quaternius.md

## Decisão provisória

Não foi confirmado um único pacote gratuito que reúna tudo o que o projeto precisa e combine com o cenário histórico planejado. Portanto:

1. Não importar uma mistura aleatória de modelos.
2. Escolher uma única direção visual para o protótipo.
3. Priorizar personagens, construções, veículos, mobiliário, vegetação, ferramentas cenográficas e objetos de missão não perigosos.
4. Preferir GLB com materiais incorporados.
5. Conferir a licença na página original de cada coleção antes de integrar.
6. Manter os modelos em uma pasta própria, sem substituir os placeholders até a validação visual e técnica.

## Pipeline de integração proposto

1. Selecionar uma coleção-base e registrar a licença.
2. Baixar apenas os assets necessários ao primeiro mapa.
3. Conferir escala, origem/pivô, materiais, número de polígonos e tamanho dos arquivos.
4. Testar carregamento GLB no Three.js.
5. Criar uma cena de teste isolada.
6. Só então substituir os placeholders no mapa principal.

## Showroom entregue

Foi adicionado `showroom.html` com `static/showroom.js`, baseado em Three.js r170 e no GLTFLoader oficial da mesma versão. Permite carregar vários GLB e GLTF autocontidos no próprio navegador, comparar dimensões, meshes, triângulos, vértices e quantidade de clipes de animação. Os arquivos não são enviados ao servidor. A ferramenta também está acessível no servidor LAN em `/showroom.html`.

Limite conhecido: GLTF que referencia texturas ou buffers em arquivos externos não é resolvido pelo seletor atual; usar GLB com recursos incorporados.

## Próxima entrega técnica

Validar o showroom em navegador real e selecionar uma coleção-base antes de substituir qualquer placeholder da campanha.

## Transparência do estado

O showroom e seus módulos locais foram adicionados ao repositório. Os módulos GLTFLoader e BufferGeometryUtils são código auxiliar oficial do Three.js r170, sob a licença MIT do projeto. Nenhum modelo externo de jogo foi baixado ou integrado à campanha; os placeholders do gameplay permanecem intactos. O showroom ainda precisa de validação em navegador real e teste com arquivos GLB representativos.
