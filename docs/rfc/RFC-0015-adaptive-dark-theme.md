---
title: RFC-0015 — Tema escuro adaptável
status: Implemented
created: 2026-12-15
---

## 1. Overview

Definir um tema claro/escuro para o site de currículo, sem alterar conteúdo nem layout. O modo inicial é Automático e segue a preferência de cores do sistema/navegador, inclusive mudanças enquanto a página está aberta. A escolha manual persiste entre visitas e prevalece até o usuário retornar a Automático. A implementação deverá harmonizar a paleta escura com os tons navy e azul já usados, preservando a identidade visual.

O projeto é um site estático em HTML/CSS/JavaScript vanilla: `index.html`, estilos globais em `css/styles.css` e scripts em `js/`. Não há tema escuro atualmente. Não foi encontrado `CONTEXT.md` nem RFC anterior neste repositório; a numeração segue a sequência informada (0014 → 0015). No cabeçalho, mostrar somente um botão com ícone representando o modo atual; sua ativação abre um menu de opções.

## 2. Domain Entities (DDD)

- **Preferência de tema** (value object): `auto`, `light` ou `dark`; representa a escolha persistida do visitante.
- **Tema efetivo** (value object): `light` ou `dark`; resultado aplicado à interface.
- **Resolvedor de tema** (domain service): em `auto`, deriva o tema efetivo da preferência do sistema; nos modos manuais, usa a escolha explícita.
- **Preferência do visitante** (aggregate): estado da seleção e sincronização com a interface e armazenamento local.

## 3. Contracts

### Input

```ts
type ThemePreference = "auto" | "light" | "dark";
type SystemColorScheme = "light" | "dark";
type ThemeState = {
  preference: ThemePreference; // "auto" se ausente, inválida ou inacessível no armazenamento
  effectiveTheme: SystemColorScheme;
};
type SetThemePreference = { preference: ThemePreference };
```

Fonte do sistema: `prefers-color-scheme`; sua alteração só atualiza o tema efetivo quando `preference === "auto"`. Chave persistida versionável: `theme-preference`, com valor igual a `ThemePreference`.

### Output

```ts
type ThemeUpdate = {
  preference: ThemePreference;
  effectiveTheme: SystemColorScheme;
  colorScheme: SystemColorScheme; // valor correspondente para color-scheme
};
```

O estado efetivo deve ser refletido num atributo estável do documento (por exemplo, `data-theme="light|dark"`). No cabeçalho, um botão semântico com nome acessível e ícone do modo atual abre um menu semântico com as escolhas `Automatic`, `Light` e `Dark`, cada uma identificada por ícone e rótulo textual. O menu expõe claramente a opção selecionada; ícones e cor não são o único meio de comunicar modo ou seleção. A escolha fecha o menu e atualiza a preferência conforme o contrato.

### Events

- **Consumidos:** inicialização da página; alteração de `prefers-color-scheme`; seleção de preferência pelo usuário.
- **Emitidos:** preferência persistida após seleção manual; tema efetivo atualizado após inicialização, seleção ou mudança do sistema em modo automático.

## 4. Business Rules

| ID | Rule | Validation |
|----|------|-----------|
| RN-01 | Sem preferência válida armazenada, iniciar em `auto`. | Limpar armazenamento e verificar que o modo Automático está selecionado. |
| RN-02 | Em `auto`, o tema efetivo corresponde à preferência do sistema e acompanha suas mudanças em tempo real. | Simular ambos os esquemas e alternar com a página aberta. |
| RN-03 | `light` e `dark` prevalecem sobre o sistema e persistem entre visitas; somente selecionar `auto` devolve o controle ao sistema. | Alternar sistema, recarregar e conferir os três modos. |
| RN-04 | Valor armazenado inválido ou armazenamento indisponível não pode impedir a página de renderizar; usar `auto` como fallback. | Forçar valor inválido e falha de leitura/escrita; página e seletor continuam utilizáveis. |
| RN-05 | Aplicar a preferência o mais cedo possível, antes da renderização visível, para reduzir flash de tema incorreto; se não for viável, preservar funcionamento e documentar a limitação na implementação. | Recarregar repetidamente em ambos os temas e inspecionar o primeiro frame. |
| RN-06 | Ambos os temas devem manter WCAG AA: texto normal ≥ 4,5:1; elementos não textuais de interface/estados e indicadores visuais relevantes ≥ 3:1. | Medir combinações efetivamente renderizadas em cada tema; não considerar cumprido sem validação. |
| RN-07 | Ajustar foco visível, links, superfícies, bordas e estados interativos nos dois temas sem remover conteúdo ou alterar a estrutura/layout. | Inspeção visual e testes de interação em claro e escuro. |
| RN-08 | O cabeçalho exibe somente o botão/ícone do modo atual; ativá-lo abre menu com `Automatic`, `Light` e `Dark`, cada opção com ícone e rótulo. | Verificar cabeçalho fechado e menu aberto; confirmar ícone e rótulo de cada opção. |
| RN-09 | O menu e o botão são semânticos e acessíveis por teclado e leitor de tela; estado selecionado é anunciado, e selecionar uma opção fecha o menu. | Testar navegação/ativação por teclado e leitura do nome, estado e opções por tecnologia assistiva. |
| RN-10 | No tema escuro, o polaroid do retrato mantém moldura clara e os ícones de redes sociais têm contraste e visibilidade adequados. | Inspecionar o retrato e os ícones no tema escuro e validar seus contrastes. |

## 5. Flows

**Inicialização e modo Automático**

```text
Abrir página → ler preferência (falha/ausente/inválida → auto)
            → resolver via prefers-color-scheme → aplicar tema e color-scheme
            → mudança do sistema? → sim: atualizar tema efetivo
```

Falhas: armazenamento indisponível → operar em memória no modo automático; preferência do sistema indisponível → fallback claro. Em ambos, a página e o seletor permanecem funcionais.

**Seleção manual**

```text
Selecionar Claro/Escuro → atualizar preferência e tema efetivo
                        → tentar persistir → visitas seguintes mantêm escolha
Selecionar Automático → preferência auto → resolver pelo sistema
                      → mudanças futuras do sistema atualizam o tema
```

Falhas: gravação negada → aplicar escolha na sessão, sem quebrar a interface; valor persistido inesperadamente inválido → ignorar e iniciar em Automático.

**Abertura e seleção no menu**

```text
Ativar botão do cabeçalho → abrir menu de modos
Selecionar Automatic/Light/Dark → atualizar preferência/tema → fechar menu
```

Falhas: menu não pode abrir ou fechar por falha de interação → manter botão operável e permitir nova tentativa; seleção não persistida por indisponibilidade de armazenamento → aplicar na sessão e fechar o menu.

## 6. Constraints

- Sem dependência de serviço remoto para preferência ou seleção de tema.
- Definir `color-scheme` coerente com o tema efetivo para controles nativos.
- Botão e menu operáveis por teclado e compreensíveis por leitor de tela; foco perceptível em ambos os temas. O botão indica o modo atual; o menu comunica opção selecionada e fecha após seleção.
- Preservar conteúdo, responsividade e layout existente, incluindo viewport de 320 px.
- No tema escuro, preservar moldura clara do polaroid do retrato e tornar ícones de redes sociais visíveis e contrastantes.
- Não introduzir transição obrigatória. Se houver transição visual, respeitar `prefers-reduced-motion: reduce`.
- Contraste é requisito a validar antes de considerar a implementação conforme; esta RFC não declara valores medidos ou conformidade já alcançada.

## 7. Acceptance Criteria

- [ ] Na ausência de escolha salva, o botão do cabeçalho representa o modo Automático e o tema acompanha `prefers-color-scheme`.
- [ ] Mudança do esquema do sistema atualiza a página imediatamente apenas quando Automático está selecionado.
- [ ] Claro e Escuro são persistidos entre visitas e prevalecem sobre o sistema até selecionar Automático.
- [ ] Falhas ou valores inválidos de armazenamento não impedem carregamento, interação ou troca de tema.
- [ ] O tema é aplicado antes da renderização visível sempre que viável; avaliar o primeiro frame em recarga.
- [ ] Cabeçalho fechado mostra somente botão/ícone do modo atual; ao ativar, abre menu semântico com `Automatic`, `Light` e `Dark`, cada opção com ícone e rótulo.
- [ ] Botão e opções são alcançáveis e acionáveis por teclado; leitor de tela anuncia nomes e estado selecionado; escolher uma opção fecha o menu, sem armadilha de foco.
- [ ] Foco, links, superfícies, bordas e estados interativos são distinguíveis nos dois temas; `color-scheme` acompanha o tema.
- [ ] No tema escuro, a moldura do polaroid do retrato permanece clara e os ícones de redes sociais têm contraste/visibilidade adequados.
- [ ] Em viewport de 320 px, seletor e conteúdo continuam acessíveis sem perda de conteúdo nem quebra de layout.
- [ ] Testar contraste em ambos os temas: texto normal ≥ 4,5:1 e elementos de interface não textuais/indicadores ≥ 3:1; registrar resultados da validação.
- [ ] Se houver transições, verificar que movimento reduzido as desativa ou minimiza.

## 8. Implementation and Validation

- **Status:** implementado em HTML/CSS/JavaScript vanilla.
- O cabeçalho usa um controle nativo `<details>/<summary>` com ícone do modo atual e opções `Automatic`, `Light` e `Dark`; cada opção tem rótulo textual, estado `aria-pressed` e ícone. A escolha fecha o painel e devolve o foco ao acionador; Escape fecha e também devolve o foco.
- No tema escuro, o polaroid usa superfície azul-clara; os links sociais e todas as opções da coluna de perfil compartilham uma superfície clara com texto navy. Os ícones sociais existentes foram mantidos.
- O ícone do tema fica no limite direito do cabeçalho, depois de “Get in touch”.
- Testes executados: 62 testes Python; 4 testes Node (preferência automática e mudanças do sistema, persistência, fallback de armazenamento, contrastes); verificação de sintaxe JS e `git diff --check`.
- Verificação em navegador: seleção e atualização do tema refletidas no acionador; painel acessível na árvore de acessibilidade; sem overflow horizontal entre 320 px e 1440 px; botão de tema no canto direito após “Get in touch” e opção do menu disponível quando a navegação móvel abre.
- Contraste dos tokens de controle medido: borda `#7d8da0` sobre papel branco 3,39:1; borda `#657f99` sobre papel escuro `#102238` 3,86:1. As combinações de texto incluídas no teste atendem 4,5:1; foco e bordas são verificados contra papel e superfície no teste automatizado.
- Revisão visual por captura de imagem não foi concluída; a ferramenta de análise visual estava indisponível. Recomendável revisão humana final.
