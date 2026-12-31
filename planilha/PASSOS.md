# Ligar a página de captura na planilha do Google

Leva uns 5 minutos. Você só faz isso uma vez.

## 1. Criar a planilha

1. Abra https://sheets.new (já logado na sua conta Google).
2. Dê um nome, por exemplo **Leads Meu 2027**.

## 2. Colar o script

1. Na planilha, vá em **Extensões > Apps Script**.
2. Apague o que estiver escrito no editor.
3. Cole todo o conteúdo do arquivo `planilha/apps-script.gs`.
4. Clique no disquete (**Salvar**).

## 3. Publicar como app da Web

1. Clique em **Implantar > Nova implantação**.
2. Na engrenagem ao lado de "Selecionar tipo", escolha **App da Web**.
3. Preencha:
   - Descrição: `captura meu 2027`
   - Executar como: **Eu**
   - Quem pode acessar: **Qualquer pessoa**
4. Clique em **Implantar**.
5. O Google pede permissão: **Autorizar acesso**, escolha sua conta, clique em **Avançado** e depois em **Acessar (não seguro)**. O aviso aparece porque o script é seu e não passou pela verificação do Google. Ele só mexe nesta planilha.
6. Copie a **URL do app da Web** (termina em `/exec`).

Teste: abra essa URL no navegador. Tem que aparecer só `ok`.

## 4. Colocar a URL no site

1. Abra o arquivo `config.js` (na raiz do projeto).
2. Troque `COLE_AQUI_A_URL_DO_APPS_SCRIPT` pela URL que você copiou, mantendo as aspas.
3. Salve e publique (commit e push). Em 1 ou 2 minutos o GitHub Pages atualiza.

Ou mande a URL para o Atlas que ele troca e publica.

## 5. Conferir

1. Abra a página, preencha com um e-mail seu e envie.
2. Na planilha aparece a aba **Leads** com a linha nova.

## Se der errado

- **Não aparece nada na planilha:** confira se "Quem pode acessar" ficou em **Qualquer pessoa** e se a URL no `config.js` termina em `/exec` (e não em `/dev`).
- **Mudei o script e nada mudou:** em **Implantar > Gerenciar implantações**, clique no lápis, escolha **Nova versão** e implante de novo. A URL continua a mesma.
- **E-mail repetido:** o script não grava o mesmo e-mail duas vezes.
