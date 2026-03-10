A seguir está uma **especificação funcional e técnica** para um sistema de gestão de tarefas **extremamente simplificado**, com foco em checklist hierárquico, separação clara entre frontend e backend, integração via API e desenvolvimento orientado a testes.

## 1. Objetivo do sistema

Construir um sistema web simples para gerenciamento de tarefas em formato de checklist, permitindo que o usuário:

* crie tarefas;
* edite tarefas;
* exclua tarefas;
* marque tarefas como concluídas;
* liste tarefas;
* organize tarefas em até **2 subníveis hierárquicos**.

### Interpretação adotada para a hierarquia

Para evitar ambiguidade, a regra será:

* **Nível 0**: tarefa principal
* **Nível 1**: subtarefa
* **Nível 2**: sub-subtarefa

Não será permitido criar itens abaixo do nível 2.

---

## 2. Escopo do MVP

O sistema será um checklist hierárquico minimalista, sem recursos avançados como:

* autenticação de usuários;
* múltiplos projetos;
* anexos;
* comentários;
* etiquetas;
* prazos;
* prioridades;
* compartilhamento.

Tudo isso fica fora do MVP.

---

## 3. Arquitetura proposta

Como base tecnicamente coerente:

* **Frontend:** React
* **Backend:** Python
* **Integração:** API REST JSON
* **Persistência:** banco relacional leve, preferencialmente SQLite no MVP
* **Testes:** TDD em frontend e backend

### Stack sugerida

#### Frontend

* React
* Vite
* TypeScript
* React Testing Library
* Vitest
* Axios ou Fetch API
* CSS simples ou Tailwind, se desejar rapidez visual

#### Backend

* Python 3.12+
* FastAPI
* SQLAlchemy
* Pydantic
* Pytest
* SQLite
* Alembic para migrações

### Justificativa técnica

* **FastAPI** reduz atrito na criação da API e já traz tipagem, validação e documentação automática.
* **SQLite** é suficiente para o MVP e simplifica setup.
* **React + TypeScript** fornece interface moderna com tipagem.
* **Vitest + Pytest** oferecem feedback rápido, coerente com TDD.

---

## 4. Visão geral do produto

O sistema deve apresentar uma interface única e simples contendo:

* formulário para criar tarefa;
* listagem hierárquica das tarefas;
* ação de concluir/reabrir;
* ação de editar;
* ação de excluir;
* ação de adicionar subtarefa quando permitido.

O comportamento central é o de um **checklist hierárquico minimalista**.

---

## 5. Perfis de usuário

### Usuário único

Para o MVP, assume-se um único usuário local ou uma base sem autenticação.

Consequências:

* não há controle de acesso;
* todas as tarefas pertencem ao contexto global da aplicação;
* não há multiusuário.

---

## 6. Requisitos funcionais

## RF01 — Criar tarefa principal

O sistema deve permitir cadastrar uma tarefa principal com:

* título obrigatório;
* descrição opcional.

### Regras

* título não pode ser vazio;
* título deve ter limite máximo definido, por exemplo 120 caracteres;
* descrição pode ser vazia;
* a tarefa nasce como **não concluída**.

---

## RF02 — Criar subtarefa

O sistema deve permitir cadastrar uma subtarefa vinculada a uma tarefa existente.

### Regras

* só pode ser criada se a tarefa pai estiver no nível 0 ou nível 1;
* se o pai estiver no nível 2, a operação deve ser bloqueada;
* a subtarefa herda apenas o vínculo hierárquico, sem herdar status automaticamente.

---

## RF03 — Editar tarefa

O sistema deve permitir editar:

* título;
* descrição.

### Regras

* manter validações do cadastro;
* a edição não altera automaticamente relações hierárquicas;
* mover tarefa de pai não faz parte do MVP.

---

## RF04 — Excluir tarefa

O sistema deve permitir excluir uma tarefa.

### Regra de negócio adotada

Ao excluir uma tarefa, **todas as subtarefas descendentes devem ser excluídas em cascata**.

### Justificativa

Num sistema extremamente simplificado, exclusão em cascata é mais previsível e reduz complexidade de interface.

---

## RF05 — Marcar tarefa como concluída

O sistema deve permitir marcar ou desmarcar uma tarefa como concluída.

### Regras possíveis

Há duas interpretações comuns:

1. concluir apenas a tarefa selecionada;
2. concluir a tarefa e todo o subárvore.

Para o MVP, recomendo a mais simples e menos surpreendente:

* **a ação afeta apenas a tarefa selecionada**.

---

## RF06 — Listar tarefas

O sistema deve permitir listar todas as tarefas em estrutura hierárquica.

### Regras

* a listagem deve preservar a relação pai-filho;
* a ordenação padrão pode ser por data de criação ascendente;
* deve ser possível visualizar claramente o nível de profundidade.

---

## RF07 — Limite de profundidade

O sistema deve impedir criação de tarefas com profundidade superior a 2 subníveis.

### Regra formal

Se `depth > 2`, a API deve rejeitar com erro de validação.

---

## RF08 — Visualizar status

O sistema deve exibir para cada item:

* título;
* descrição, se existir;
* status concluído/pendente;
* ações disponíveis.

---

## 7. Requisitos não funcionais

## RNF01 — Simplicidade

A solução deve priorizar baixo acoplamento, baixa complexidade e rápida manutenção.

## RNF02 — Testabilidade

Toda lógica relevante deve ser coberta por testes automatizados.

## RNF03 — Separação de responsabilidades

Frontend e backend devem ser projetos independentes, comunicando-se exclusivamente por API.

## RNF04 — Clareza da API

A API deve ter contratos estáveis, validações explícitas e respostas padronizadas.

## RNF05 — Performance adequada ao MVP

A aplicação deve responder bem com algumas centenas de tarefas sem necessidade de otimizações avançadas.

## RNF06 — Portabilidade

O projeto deve rodar localmente com setup simples.

---

## 8. Modelo de domínio

## Entidade principal: Task

### Campos sugeridos

* `id`: identificador único
* `title`: texto obrigatório
* `description`: texto opcional
* `completed`: boolean
* `parent_id`: referência opcional para a própria tabela
