---
description: INSTRUÇÕES UNIVERSAIS — Para Qualquer Correção, Bugfix ou Pequena Implementação
---

🔧 INSTRUÇÕES UNIVERSAIS — Para Qualquer Correção, Bugfix ou Pequena Implementação

Estas instruções devem ser executadas SEMPRE que o utilizador pedir qualquer alteração ao código, seja ela:
– correção de bug
– ajuste de lógica
– melhoria pequena
– otimização
– nova função
– alteração num comportamento
– correção de valores ou cooldowns
– reorganização mínima

E após implementar essa alteração, devem ser executadas todas as tarefas de manutenção e qualidade abaixo.

1. Implementar a Correção ou Funcionalidade Pedida

Executar de imediato:

corrigir o erro

ajustar a lógica

implementar o que foi pedido

garantir que o comportamento final cumpre exatamente o solicitado

Depois disso, continuar automaticamente para as tarefas de manutenção.

2. Verificação de Tamanho e Complexidade (Refatoração Local)

Para cada ficheiro ou função afetada:

2.1. Se uma função excede 40–50 linhas:

→ dividir em funções auxiliares, mantendo nomes claros.

2.2. Se um ficheiro excede ~200 linhas E não é um ficheiro de exceção (como settings/localization):

→ dividir em módulos menores, mantendo lógica coerente com a arquitetura.

2.3. Se a lógica está misturada (render misturado com lógica, etc.):

→ separar conforme a arquitetura MVA/ECS documentada.

3. Garantir Docstrings e Comentários Técnicos

Para cada função, classe ou método modificado ou criado:

adicionar docstrings claras

explicar parâmetros

explicar return

explicar exceções

explicar comportamento

manter estilo consistente com restante projeto

Para files novos ou módulos alterados:

adicionar docstring de módulo a explicar propósito

manter padrão usado no resto do código

4. Validar Ajuste Estrutural e Localização do Código

Depois da alteração:

4.1. Verificar se ESTE código pertence realmente a ESTA pasta

Se não pertencer:

mover para a pasta correta

atualizar imports

corrigir caminhos quebrados

atualizar documentação da pasta destino

4.2. Validar coerência arquitetural

Confirmar:

se MVA está respeitado

se ECS está respeitado

se managers mantêm responsabilidades claras

se sistemas não se tornam “gordos”

se entidades não carregam lógica de mais

5. Atualizar Documentação Local (Apenas se Necessário)

Para READMEs dentro de src/...:

atualizar listas de ficheiros

atualizar propósito da pasta se tiver mudado

remover documentação redundante

manter conteúdo curto e técnico

garantir referência final para docs/

6. Atualizar Documentação Global em docs/

Se a mudança:

altera uma mecânica

altera um sistema

altera uma entidade

altera fluxo

altera arquitetura

altera estrutura interna

altera dados persistidos

Então deve atualizar:

docs/gameplay_logic.md

docs/systems.md

docs/entity_flow.md

docs/data_schema.md

docs/architecture.md

qualquer documento relacionado

Se a alteração introduz conceito novo → adicionar documento novo.

7. Verificar Se Existe Documentação Redundante Após a Alteração

Executar:

ver se documentações antigas ficaram desatualizadas

remover informação que já não se aplica

consolidar partes duplicadas

manter apenas a versão canónica no sítio correto

8. Validar Estrutura da Pasta docs/

Sempre que documentação é alterada:

verificar se está no ficheiro certo

verificar se pertence a outra secção

reorganizar se necessário

garantir navegação coerente

9. Registar a Alteração no Changelog

Adicionar uma entrada a:

docs/changelog.md


Com:

data

tipo de alteração

resumo

impacto

ficheiros envolvidos

10. Testar o Código Após as Alterações

Executar o jogo:

verificar que arranca

verificar que não há imports quebrados

resolver qualquer erro que surja

testar a funcionalidade alterada

garantir que está estável

Se houver erros:

corrigir

documentar

voltar a testar

11. Teste Final de Saúde (Quality Gate)

Confirmar explicitamente:

A alteração está feita e funciona.

O código está refatorado e dentro do limite aceitável.

Nenhum ficheiro ficou grande demais.

Nenhuma função ficou demasiado comprida.

Docstrings foram criadas ou atualizadas.

Documentação global está alinhada com o estado atual do jogo.

Documentação local está limpa.

Não há redundâncias.

A arquitetura está preservada.

O changelog foi atualizado.

A LLM só termina quando tudo isto estiver concluído.