# Meu 2027

Planner grátis de 2027, versão Essencial (Hoje, Resumo do dia e da semana, até 3 sonhos), com página de captura.

Site: https://fabriciomalheiros-art.github.io/planner-2027/

## O que tem aqui

| Caminho | O que é |
|---|---|
| `index.html` | página de captura (nome, e-mail, WhatsApp opcional) |
| `obrigado.html` | entrega: abrir o app, baixar o arquivo, copiar o prompt |
| `privacidade.html` | política de privacidade |
| `config.js` | URL do Apps Script que grava os cadastros |
| `app/` | o planner como app (PWA): instala no celular e abre sem internet |
| `download/meu-planner-2027.html` | o planner num arquivo só, sem nenhuma imagem, abaixo de 120 KB |
| `download/prompt.txt` | prompt para recriar o planner no Claude |
| `planilha/` | script da planilha do Google e o passo a passo (`PASSOS.md`) |
| `src/planner.html` | código-fonte do planner (os dois builds saem dele) |
| `tools/build.py` | gera `app/index.html` e o download |
| `midia/` | prints e imagem de compartilhamento |

## Gerar de novo depois de mexer no planner

```bash
pip install pillow
python3 tools/build.py            # usa o esbuild se estiver no PATH (ou --esbuild caminho; npx esbuild serve)
```

Ao mudar arquivos do app, suba `VERSAO` em `tools/build.py` para o celular baixar a versão nova.

## Dados

O que a pessoa registra no planner fica só no navegador dela (localStorage, prefixo `meu2027:`).
Os cadastros da página de captura vão para a planilha do Google pelo Apps Script.
