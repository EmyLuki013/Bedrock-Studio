# Bedrock Studio

Base PySide6 da interface gráfica do BedrockAPI.

## Executar

```bat
python app\main.py
```

> Requer `PySide6` (`pip install PySide6`).

## Estrutura de um projeto vazio

```
<Nome do Addon>/
├── .bedrockstudio.json
├── pack_icon.png
├── BP/<Nome do Addon> BP/
│   ├── manifest.json
│   ├── pack_icon.png
│   └── texts/en_US.lang, texts/languages.json
└── RP/<Nome do Addon> RP/
    ├── manifest.json
    ├── pack_icon.png
    └── texts/en_US.lang, texts/languages.json
```

Os geradores em `api/addon_api` continuam sendo usados apenas para gerar JSON; o Bedrock Studio lê os arquivos da pasta do addon e exibe a estrutura.

## Estrutura do código

- `main.py` — ponto de entrada (QApplication, tema e janela principal).
- `core/project.py` — modelo `Project` e leitura/escrita de `.bedrockstudio.json`.
- `core/icons.py` — geração do `pack_icon.png` padrão, conversão de imagens e carregamento dos ícones.
- `core/project_structure.py` — criação de `BP/<Nome> BP` e `RP/<Nome> RP`, arquivos padrão, regras de pastas base e leitura da árvore.
- `core/manifest.py` — leitura/escrita de `manifest.json` e sincronização com `texts/en_US.lang`.
- `core/api_catalog.py` — catálogos de componentes lidos por introspecção de `addon_api.item` (30) e `addon_api.block` (16), além de `FormatVersion`.
- `core/item_groups.py` — lista de `itemGroup` lida de `addon_api.definitions.GroupCategory` (87 grupos com rótulos em português).
- `core/item_service.py` — leitura/edição de itens e geração via `addon_api.Item`.
- `core/block_service.py` — leitura/edição de blocos e geração via `addon_api.Block` (JSON, lang, `blocks.json` e `terrain_texture.json`).
- `core/entity_service.py` — criação básica de entidades (BP/RP, lang, textura e modelo opcionais) e edição preservando campos extras.
- `core/texture_catalog.py` — leitura/escrita de `item_texture.json` e `terrain_texture.json` e listas de identificadores recomendados.
- `core/workspace_state.py` — persistência (QSettings) de pastas expandidas e abas abertas por projeto.
- `core/project_manager.py` — registro e persistência em `%APPDATA%\Bedrock Studio\projects.json`, criação, edição, importação e exclusão.
- `ui/projects_window.py` — tela inicial de projetos.
- `ui/widgets/project_card.py` — card interativo com ícone.
- `ui/dialogs/project_dialog.py` — diálogo de criação/edição com namespace automático e seleção de ícone.
- `ui/workspace/workspace_window.py` — janela de edição com abas, menu **+ Novo**, árvore persistente e ações de pasta/item.
- `ui/workspace/tree_widget.py` — árvore de arquivos com menu de contexto e drag-and-drop.
- `ui/workspace/image_viewer.py` — visualizador de imagens (.png, .jpg etc.) com ajuste e zoom.
- `ui/workspace/manifest_editor.py` — editor visual em blocos do `manifest.json`.
- `ui/workspace/item_dialog.py` — diálogo de criação de item ou bloco.
- `ui/workspace/entity_dialog.py` e `entity_editor.py` — criação/edição básica de entidades.
- `ui/workspace/item_editor.py` — editor em blocos de itens e blocos com paleta arrastável da API.
- `ui/workspace/texture_atlas_editor.py` — editor visual de `item_texture.json` e `terrain_texture.json`, com busca por nome.
- `ui/flow_layout.py` e `ui/styles.py` — layout responsivo e folha de estilos escura (scrollbars, abas e blocos).

## Ações disponíveis

Tela de projetos: criar (`Ctrl+N`), importar (`Ctrl+I`), abrir (`Ctrl+O` / duplo clique), editar (`F2`), excluir (`Delete`), buscar e deselecionar clicando no espaço vazio.

Janela de trabalho:
- **Abas no topo** para alternar entre manifests, itens, blocos, texturas e imagens, com `*` em abas alteradas e estado salvo por projeto.
- **+ Novo**: menu com **Item...**, **Bloco...** e **Entidade...** (mesmo menu no botão direito da árvore). Itens usam `addon_api.Item`; blocos usam `addon_api.Block` e atualizam `blocks.json`, `texts/en_US.lang` e `terrain_texture.json`; entidades são básicas por enquanto (BP/RP, textura e modelo opcionais, sem paleta de componentes), geradas via `addon_api.Entity`.
- **Árvore lateral**: abre apenas `BP` e `RP` inicialmente e salva quais pastas estavam expandidas. Clicar em pasta só expande/recolhe (não abre aba). Botão direito permite criar pasta, renomear, excluir e **Novo** (Item/Bloco).
- **Pastas base** (`BP`, `RP`, `<Nome> BP/RP`, `texts`, `items`, `textures`, `biomes`, etc.) não podem ser renomeadas; para excluí-las é exigida confirmação explícita. Subpastas criadas dentro delas podem ser criadas, renomeadas, excluídas e receber itens/blocos arrastados.
- **Imagens** (`.png` etc.) abrem em aba própria com *Ajustar*, *100%* e zoom.
- **Editores de textura**: `item_texture.json` e `terrain_texture.json` com lista/array editável de objetos, **campo de pesquisa por nome**, seleção de imagem PNG e preservação de campos como `num_mip_levels`/`padding`. Os identificadores cadastrados são recomendados em `minecraft:icon` (itens) e `minecraft:material_instances` (blocos).
- **Editores em blocos**: paleta com os componentes da API arrastáveis para a pilha; componentes fora da API (de projetos externos) continuam visíveis e editáveis, mas não entram na paleta. Grupos de menu vêm de `GroupCategory` e a versão de formato de `FormatVersion`.
