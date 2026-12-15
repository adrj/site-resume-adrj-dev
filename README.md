# Portfólio Adalto dos Reis Júnior (site-resume-adrj-dev)

Site estático de currículo e portfólio, publicado com GitHub Pages. O repositório previsto é `site-resume-adrj-dev`, com branch principal `main`.

> **Estado atual:** repositório público criado em `https://github.com/adrj/site-resume-adrj-dev`. O primeiro push/deploy ainda está pendente. O DNS foi configurado pelo proprietário, mas a resolução/validação ainda precisa ser confirmada; não se afirma que o site esteja online.

## Pré-requisitos

- Python 3.12
- Node.js 22
- Bash

## Fluxo de publicação

O workflow `.github/workflows/pages.yml` executa em três situações:

| Evento | Comportamento |
|---|---|
| Pull request para `main` | Valida (testes, sintaxe JS, empacotamento). **Não publica.** |
| Push em `main` | Valida e publica no GitHub Pages. |
| `workflow_dispatch` com branch `main` selecionada | Valida e publica no GitHub Pages. |

O job `build` roda os testes e gera o artifact. O job `deploy` só executa para push ou dispatch em `main`.

### Artifact publicado (allowlist)

O script `scripts/package-pages.sh` copia somente:

- `index.html`
- `favicon.svg`
- `CNAME`
- `assets/`
- `css/`
- `js/`

Qualquer outro arquivo do repositório fica fora do site publicado. O script também recusa:

- diretório de saída igual à raiz do repositório;
- diretório de saída aninhado no conteúdo do site;
- diretório de saída já existente;
- `CNAME` diferente do domínio configurado no próprio arquivo.

## Validação local

Execute a partir da raiz do projeto.

```bash
# 1. Testes Python
python3 -m unittest discover -s tests

# 2. Sintaxe dos scripts JavaScript
node --check js/back-to-top.js
node --check js/profile-transition.js
node --check js/technology-carousel.js

# 3. Empacotamento do conteúdo público
bash scripts/package-pages.sh _site
ls _site
```

O diretório `_site/` é ignorado pelo Git. Remova-o com `rm -r _site` somente se ele foi gerado por esse teste e não for necessário.

Se o empacotamento falhar com `Refusing to overwrite`, escolha outro diretório de saída ou remova a saída anterior somente após confirmar que ela foi gerada pelo teste.

## Passos manuais após criar o repositório remoto

Estes passos ainda não foram feitos. Execute-os somente quando o repositório existir no GitHub.

1. **Ativar GitHub Pages por Actions.** Em *Settings > Pages > Build and deployment > Source*, selecione **GitHub Actions**.
2. **Definir o domínio no GitHub.** Em *Settings > Pages > Custom domain*, informe `adrj-dev.astrobit.me` e salve. O arquivo `CNAME` no artefato não substitui essa configuração quando se usa um workflow personalizado.
3. **Configurar o DNS.** Na zona DNS `astrobit.me`, crie um registro CNAME com nome/host `adrj-dev` apontando para `adrj.github.io`. Isso corresponde ao domínio `adrj-dev.astrobit.me` gravado no arquivo `CNAME`.
4. **Aguardar a propagação do DNS.** Pode levar até 24 horas. Confirme em *Settings > Pages* que o domínio foi validado.
5. **Ativar Enforce HTTPS.** Em *Settings > Pages*, marque **Enforce HTTPS** quando a opção estiver disponível, após a emissão do certificado.

## Próximos passos

- Depois de publicar, confirme o domínio e o HTTPS em um navegador.
- Para alterar conteúdo, edite os arquivos locais, rode a validação e abra um pull request para `main`.
