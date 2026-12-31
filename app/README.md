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
- `core/project_structure.py` — criação de `BP/<Nome> BP` e `RP/<Nome> RP`, arquivos padrão e leitura da árvore de arquivos.
- `core/manifest.py` — leitura/escrita de `manifest.json` e sincronização com `texts/en_US.lang`.
- `core/api_catalog.py` — catálogo dos 30 componentes de item lido por introspecção de `addon_api.item`.
- `core/item_service.py` — leitura de itens existentes e geração via `addon_api.Item` (JSON, lang e textura), preservando componentes desconhecidos.
- `core/project_manager.py` — registro e persistência em `%APPDATA%\Bedrock Studio\projects.json`, criação, edição, importação e exclusão.
- `ui/projects_window.py` — tela inicial de projetos.
- `ui/widgets/project_card.py` — card interativo com ícone.
- `ui/dialogs/project_dialog.py` — diálogo de criação/edição com namespace automático e seleção de ícone.
- `ui/workspace/workspace_window.py` — janela de edição do addon (árvore de arquivos lida do disco + área de editores).
- `ui/workspace/manifest_editor.py` — editor visual em blocos do `manifest.json` (cabeçalho, módulos, dependências e metadados).
- `ui/workspace/item_dialog.py` — criação de item (nome, identificador, formato, menu e textura).
- `ui/workspace/item_editor.py` — editor de itens em blocos: paleta arrastável com os componentes da API e pilha de blocos editáveis; componentes de projetos externos fora da lista da API aparecem e podem ser editados, mas não são oferecidos na paleta.
- `ui/flow_layout.py` e `ui/styles.py` — layout responsivo e folha de estilos escura.

## Ações disponíveis

Tela de projetos: criar (`Ctrl+N`), importar (`Ctrl+I`), abrir (`Ctrl+O` / duplo clique), editar (`F2`), excluir (`Delete`), buscar e deselecionar clicando no espaço vazio.

Editor de manifesto: editar blocos de cabeçalho, módulos, dependências e metadados, gerar UUIDs, salvar (`manifest.json` + `texts/en_US.lang`) e recarregar.

Editor de itens: **+ Novo Item** cria o item usando `addon_api.Item`; clicar em um `BP/.../items/*.json` abre o editor em blocos. Arraste ou dê duplo clique nos blocos da paleta para adicionar componentes da API, edite os campos de cada bloco e salve. Componentes que não existem na API (de projetos importados) são exibidos com um selo "fora da API" e continuam editáveis por chave/valor, mas nunca entram na paleta de criação.
