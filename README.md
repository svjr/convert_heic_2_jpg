# ConvertHEIC2JPG

Conversor de imagens HEIC (iPhone/iOS) para JPG com interface gráfica, empacotado como executável Windows autônomo.

---

## 📦 Arquivos do projeto

| Arquivo | Descrição |
|---|---|
| `convert_heic.py` | Script Python principal com GUI tkinter |
| `build.bat` | Script de build completo (instala deps + PyInstaller + ZIP) |
| `README.md` | Este arquivo |

---

## 🖥 Pré-requisitos

- **Python 3.9+** instalado e no PATH
- **pip** disponível

---

## 🚀 Build completo (um clique)

```
build.bat
```

O script faz tudo automaticamente:

1. Instala `pillow`, `pillow-heif` e `pyinstaller`
2. Gera `dist\ConvertHEIC2JPG\ConvertHEIC2JPG.exe` via PyInstaller (`--onedir --windowed`)
3. Cria `ConvertHEIC2JPG_release.zip` com todo o conteúdo de `dist\ConvertHEIC2JPG\`

---

## ▶ Executar o script Python diretamente (sem build)

```bash
# Instalar dependências
pip install pillow pillow-heif

# Executar
python convert_heic.py
```

---

## 🎯 Como usar o programa

1. Abra **ConvertHEIC2JPG.exe** (ou execute `python convert_heic.py`)
2. Clique em **Procurar…** ao lado de *Pasta de origem* → selecione a pasta com arquivos `.HEIC`
3. Clique em **Procurar…** ao lado de *Pasta de destino* → selecione onde salvar os `.JPG`
4. Clique em **▶ Converter**
5. Acompanhe o progresso e o log de execução
6. Ao finalizar, uma caixa de diálogo exibe o resumo

---

## 📂 Estrutura gerada pelo build

```
ConvertHEIC2JPG\
├── convert_heic.py
├── build.bat
├── README.md
├── dist\
│   └── ConvertHEIC2JPG\
│       ├── ConvertHEIC2JPG.exe   ← executável principal
│       └── _internal\            ← dependências (não remova)
└── ConvertHEIC2JPG_release.zip   ← arquivo para distribuição
```

---

## 📤 Distribuição

Envie o arquivo `ConvertHEIC2JPG_release.zip` ao destinatário.
Ele deve:
1. Extrair o ZIP mantendo a estrutura de pastas
2. Executar `ConvertHEIC2JPG\ConvertHEIC2JPG.exe`

> ⚠ **Não mova ou renomeie a pasta `_internal`** — o executável depende dela.

---

## 🔧 Troubleshooting

| Problema | Solução |
|---|---|
| `pillow_heif not found` | `pip install pillow-heif` |
| Executável não inicia | Verifique se `_internal\` está na mesma pasta que o `.exe` |
| Erro de permissão | Execute como Administrador ou escolha outra pasta de destino |
| Arquivo HEIC corrompido | O arquivo é ignorado; verifique o log para detalhes |
| Antivírus bloqueia o EXE | Adicione uma exceção para a pasta `dist\ConvertHEIC2JPG\` |
