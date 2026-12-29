---
source_sha: "883886c71472"
---

# Usar avaliações de mensagens { #use-message-ratings }

Pessoas podem avaliar as respostas de um agente, e as avaliações são legíveis de duas formas: no
próprio turno, e em agregado para quem quer que administre a implantação.

## Avaliando mensagens { #rating-messages }

### Avaliação positiva/negativa { #likedislike }

Cada mensagem do assistente de IA exibe dois botões:

- **Like (👍)** (avaliação positiva) — Clique para indicar que a resposta foi útil
- **Dislike (👎)** (avaliação negativa) — Clique para indicar que a resposta teve problemas

### Comportamento de alternância { #toggle-behavior }

- Clicar no mesmo botão de novo **remove** a sua avaliação
- Clicar no botão oposto **muda** a sua avaliação (Like → Dislike ou vice-versa)
- Apenas mensagens do assistente podem ser avaliadas (não as suas próprias mensagens)

### Adicionando feedback { #adding-feedback }

Quando você não gosta de uma resposta, um diálogo aparece perguntando **"What went wrong?"** (O que deu errado?)

Você pode opcionalmente fornecer um comentário (até 2000 caracteres) explicando o problema.
Este feedback é valioso para entender por que respostas não foram úteis.

Motivos comuns para não gostar:

- Informação incorreta ou alucinada
- A resposta não abordou a pergunta
- Verbosa demais ou breve demais
- Formatação ou estrutura pobre

## Contagens de avaliações { #rating-counts }

Cada mensagem mostra o número total de Likes e Dislikes de todos os usuários.
A sua própria avaliação é destacada (verde para Like, vermelho para Dislike).

## Para administradores { #for-administrators }

### Painel de avaliações { #ratings-dashboard }

Navegue para **Admin → Response Ratings** (Admin → Avaliações de Respostas) (ou `/admin/ratings`) para acessar o painel de análises.

#### Estatísticas resumidas { #summary-statistics }

- **Total ratings** (Avaliações totais) — Todas as avaliações em todo o sistema
- **Likes** (avaliações positivas) — Contagem de avaliações positivas
- **Dislikes** (avaliações negativas) — Contagem de avaliações negativas
- **Average** (Média) — Pontuação geral de satisfação (-1,0 a 1,0)

#### Gráfico de avaliações { #ratings-chart }

Um gráfico de barras mostra avaliações nos últimos 30 dias. Barras verdes representam Likes,
barras vermelhas representam Dislikes.

!!! note "A janela desta página está fixada em 30 dias"

    Para ler os mesmos números sobre um período que você escolhe, use o cartão
    **Answer quality, deployment-wide** (Qualidade de resposta, em toda a implantação) do painel, que segue o filtro de período no
    topo da página.

### Filtrando avaliações { #filtering-ratings }

Use os menus suspensos de filtro para estreitar resultados:

| Filtro | Opções |
|--------|---------|
| Tipo de avaliação | Todas / Apenas avaliações positivas / Apenas avaliações negativas |
| Comentários | Todos / Apenas com comentários |

### Tabela de avaliações { #ratings-table }

A tabela mostra avaliações individuais com:

- **Date** (Data) — Quando a avaliação foi enviada
- **Rating** (Avaliação) — 👍 Like ou 👎 Dislike
- **Comment** (Comentário) — Texto de feedback (se fornecido)
- **Message** (Mensagem) — Prévia da resposta avaliada
- **User** (Usuário) — Quem enviou a avaliação
- **Actions** (Ações) — Link para ver a conversa completa

### Exportando dados { #exporting-data }

Exporte avaliações para análise externa:

- **JSON** — Dados estruturados completos, adequados para scripts e ferramentas de análise
- **CSV** — Formato compatível com planilha para Excel ou Google Sheets

!!! tip "Exportações respeitam os filtros atuais"

    Estreite para avaliações negativas com comentários, depois exporte, e isso é o que você recebe -
    os filtros são parte da consulta, não da visão.

### Vendo conversas { #viewing-conversations }

Clique em **"View conversation"** (Ver conversa) em qualquer avaliação para abrir a interface de chat com essa conversa carregada.
Isto é útil para entender o contexto de uma avaliação.

## Página de conversas do admin { #admin-conversations-page }

Navegue para **Admin → All Conversations** (Admin → Todas as Conversas) (ou `/admin/conversations`) para ver todas as conversas de usuários.

Esta página fornece:

- Lista buscável de todas as conversas
- Filtrar por e-mail ou nome de usuário do usuário
- Filtrar por intervalo de datas (predefinido ou personalizado)
- Links rápidos para ver detalhes de conversa

## Links diretos de conversa { #direct-conversation-links }

Você pode compartilhar um link direto para uma conversa específica adicionando o parâmetro `id` à URL do chat:

```
http://localhost:3000/chat?id=550e8400-e29b-41d4-a716-446655440000
```

Isto é útil para:

- Compartilhar contexto de conversa com membros da equipe
- Marcar conversas importantes como favoritas
- Linkar de ferramentas externas ou documentação

Clique em **"View conversation"** de qualquer avaliação ou da lista de conversas do admin para abrir um link direto.

## Acesso à API { #api-access }

Para acesso programático a dados de avaliações, use os endpoints de API admin:

| Endpoint | Método | Descrição |
|----------|--------|-------------|
| `/admin/ratings` | GET | Listar avaliações com paginação e filtros |
| `/admin/ratings/summary` | GET | Estatísticas agregadas sobre `from`/`to` (datas UTC inclusivas, padronizando para os últimos 30 dias) |
| `/admin/ratings/export` | GET | Exportar avaliações (JSON/CSV) |
| `/admin/conversations` | GET | Listar todas as conversas |

!!! warning "Cada endpoint `/admin` é o superadministrador da implantação, não um papel de organização"

    A trava é `CurrentAppAdmin` — um usuário logado cujo `users.is_app_admin` é
    verdadeiro. Não há coluna `users.role`, e nenhum papel de organização tem acesso a estas
    rotas. Veja
    [permissões](../permissions.md#layer-1-usersis_app_admin-the-deployment-superadmin).
