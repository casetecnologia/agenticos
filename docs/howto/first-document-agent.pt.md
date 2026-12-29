---
source_sha: "37a9ef11651d"
title: "Construa seu primeiro agente de documentos"
description: "Dê a um agente um pequeno manual, faça uma pergunta e confira a resposta contra a fonte."
---

# Construa seu primeiro agente de documentos { #build-your-first-document-agent }

Construa um assistente que responde perguntas sobre política de equipamentos a partir de um documento. Este cenário de teste sintético oferece um fato para conferir e uma lacuna deliberada de informação. Este é um procedimento para executar, com uma execução (run) registrada como referência.

## Prepare a fonte { #prepare-the-source }

Use uma [instalação em execução](../install.md) e um modelo configurado. Siga [seu primeiro agente](../first-agent.md) para a credencial do provedor e a configuração do modelo. Os custos dependem do provedor e da configuração selecionados.

Salve este texto como `equipment-handbook.md`:

```text
Equipment requests go to the office manager.
Include the item, reason and delivery location.
```

Estes são fatos de política inventados. Nenhuma margem de gasto é declarada.

## Construa e publique { #build-and-publish }

1. Em **Conhecimento → Coleções**, abra a caixa de diálogo de criação e expanda **Embeddings**. Selecione um provedor/modelo de embedding compatível e sua credencial do cofre (vault) ou endpoint local, depois crie a coleção e envie o arquivo. Um modelo de chat sozinho é insuficiente. Aguarde o processamento e confira o status do documento.
2. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
3. Na **Caixa de ferramentas**, ative o conhecimento e vincule apenas a coleção de teste. Defina as instruções abaixo.
4. Defina um orçamento e um limite de etapas adequados ao teste, depois clique em **Publicar** para a versão que você testará.

```text
Answer equipment-policy questions from the bound handbook.
Cite the document you used.
If it does not contain the answer, say what is missing.
Do not invent policies or submit equipment requests.
```

## Confira o resultado { #check-the-result }

| Pergunta | Verificação de referência |
| --- | --- |
| Quem cuida de uma solicitação de equipamento? | Referencia o gerente do escritório, apoiado pela fonte |
| Quais detalhes devo incluir? | Item, motivo e local de entrega |
| Quanto posso gastar? | Diz que a margem está ausente da fonte |

Pergunte em uma conversa de teste nova. Inspecione a resposta e o material recuperado em [Atividade](../governance.md). Mantenha respostas incorretas ou incompletas, bem como as bem-sucedidas. Se a recuperação estiver vazia, confira o vínculo da coleção, as permissões e o processamento antes de alterar o prompt.

Altere o responsável para a equipe de instalações no arquivo de teste. Na [lista de documentos da coleção](../file-processing.md), exclua o documento de teste original e aguarde a exclusão terminar antes de enviar o arquivo editado. Enviar apenas o mesmo nome de arquivo não substitui os vetores antigos. Aguarde o processamento e repita em uma conversa nova. Confira se material obsoleto não está mais sendo recuperado.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter, pesquisa de conhecimento vinculada à única coleção. "Who handles an equipment request?" chamou `search_documents` uma vez e respondeu "equipment requests go to the office manager," com os três detalhes, citando `equipment-handbook.md`. "How much can I spend?" chamou `search_documents` duas vezes e respondeu que o manual "does not contain any information about spending limits or purchase approval thresholds." Custo nas três perguntas e uma nova tentativa abaixo: 0,043 USD.

    "Which details should I include?" primeiro retornou uma pergunta de esclarecimento ("could you clarify what you're referring to?") em vez de pesquisar — feita sozinha em uma conversa nova, a frase não carrega o tema da solicitação de equipamento. Uma segunda tentativa da mesma pergunta chamou `search_documents` e respondeu corretamente. Formule-a com o assunto nomeado se você quiser que a pesquisa seja executada na primeira tentativa.

    Depois de excluir o documento original, confirmar que a lista estava vazia e enviar o arquivo editado, a mesma primeira pergunta em uma nova conversa respondeu "equipment requests go to the facilities team" sem menção ao gerente do escritório. Custo total dos cinco turnos: 0,055 USD.

## Compartilhe o próximo passo { #share-the-next-step }

Depois de conferir o resultado, coloque o agente [no Slack](slack-handbook-assistant.md) ou escolha [outro ponto de entrada](../channels.md). A página hospedada é pública por link: use material público ou sintético ali. A escolha do canal não estabelece regras de acesso a documentos.

Antes de um piloto em equipe, atribua o [responsável pela operação](../rollout.md). Se uma etapa falhar, inclua a versão, a configuração e uma reprodução com dados sensíveis mascarados em uma [solicitação de ajuda](../help.md).
