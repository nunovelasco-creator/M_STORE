# M_STORE — Política obrigatória de integração upstream

Decisão do proprietário, 16 de dezembro de 2026. Aplicável a todas as aplicações MGU da M_STORE, atuais e futuras, com origem externa. A M_Tube é expressamente excluída da integração automática externa.

- Registar origem oficial, branch e SHA aceite; manter histórico e atribuições/licenças. Padrão definitivo: um repositório independente por aplicação, com upstream explicitamente registado e sincronização por snapshot/overlay ou integração de três vias. Novas aplicações não exigem fork nativo. Preservar repositórios, históricos, releases e URLs existentes, incluindo forks nativos legados; aplicar-lhes o mesmo mecanismo de integração, sem os eliminar ou recriar. Atualizações de outros contribuidores só entram a partir de upstreams aprovados e após validação; não importar código arbitrário de forks externos.
- Verificar a origem a cada 12 horas (cron UTC com dois horários separados por 12 horas). Integrar automaticamente apenas alterações compatíveis, mediante comparação de três vias, ou overlay reaplicado com âncoras verificadas. Nunca forçar merges nem substituir personalizações locais.
- Preservar nome, ícone, design, funcionalidades próprias, IDs, configurações, avisos e segurança de diagnóstico. Bloquear alterações sobrepostas, dependências ou runtimes não qualificados. Não importar workflows externos automaticamente.
- Executar testes originais e locais, validar compilação, pacote sem SDK proprietário, versão nova, hashes, dependências e compatibilidade. Separar execução de código externo de credenciais de publicação. Manter releases anteriores e impedir downgrade. Testes automatizados não substituem validação física com veículo parado.
- Publicar automaticamente na M_STORE quando todas as validações aplicáveis passarem. O catálogo central mantém a última versão elegível se uma atualização falhar.
- Registar conflitos e falhas com app, SHA original, ficheiros afetados, logs e ligação para a execução/issue; alertar o proprietário no chat de acompanhamento do ChatGPT através da tarefa agendada. A deteção depende da cadência de monitorização, não é uma notificação instantânea por webhook.
- Antes de ativar cada nova aplicação com upstream: configurar workflow, baseline, testes de regressão, regras de preservação, publicação e inclusão no catálogo e auditoria central; confirmar primeira execução e atualizar a monitorização do ChatGPT quando necessário.

## Documentação e página principal — regra permanente

- Cada aplicação, incluindo M_Tube e novos forks, deve possuir `.github/workflows/docs-sync.yml` na main desde a criação. Atualizar a secção gerida do README após alterações à main e publicações; verificar também de hora a hora para abranger commits/releases feitos com GITHUB_TOKEN.
- Mostrar separadamente a versão do código, as releases publicadas e o catálogo efetivamente disponível. A página principal da M_STORE deve listar aplicações e dependências com as versões e estados do catálogo real, incluindo as pendentes.
- Preservar documentação técnica, créditos, licenças, galerias e instruções. Atualizar a descrição funcional, manuais, exemplos e imagens quando a implementação muda; não inventar funcionalidades nem indicar testes físicos como concluídos. A secção automática é factual e não substitui esta revisão editorial.
- A automação documental não pode modificar código de aplicação, pacotes, configuração de segurança ou o catálogo; commits concorrentes devem ser rejeitados sem force-push. Não copiar dados de cofres privados para documentação pública.

- Cada fork/adaptação deve ainda ter `upstream-docs.yml`: copiar automaticamente a documentação original (descrições, instruções, imagens e licença), com origem e SHA explícitos, e identificar as nossas alterações específicas no topo do README. A documentação da base aceite deve ficar distinguida das novidades upstream ainda não integradas. Preservar créditos, avisos e as instruções próprias de instalação pela M_STORE. A M_Tube mantém documentação própria.

## Gestão permanente de runtimes partilhados

- Requisitos mínimos diferentes não constituem por si só incompatibilidade. Distinguir mínimos declarados de versões exatas e de artefactos de runtime concorrentes.
- Reutilizar a versão superior compatível mediante regra explícita e evidência de compatibilidade; nunca substituir por uma versão inferior. Preservar os requisitos originais dos pacotes e bloquear versões não qualificadas, conflitos reais de ABI/protocolo e artefactos concorrentes não revistos.
- Aplicar esta arquitetura a todas as aplicações atuais e futuras. A M_Tube permanece excluída da integração automática externa.
- Validar regressões, resolução de dependências e instalação sem downgrade; distinguir aprovação do catálogo de validação física no MGU parado. Não publicar runtimes não qualificados.

## Origem oficial e distribuição de dependências

- Identificar recursivamente as dependências declaradas de cada aplicação, incluindo aplicações auxiliares, ferramentas e runtimes. Registar o repositório oficial aprovado, versão, identificador, licença e proveniência de cada artefacto.
- Disponibilizar na M_STORE as dependências necessárias a partir dos releases oficiais verificados, preservando IDs, requisitos e hashes; espelhar apenas quando a licença permitir. Não substituir dependências oficiais por builds de terceiros não aprovados.
- Resolver a árvore completa antes de disponibilizar uma aplicação, detetar ciclos, requisitos incompatíveis, duplicados e downgrades; conservar a última versão elegível quando faltar uma dependência. O utilizador não deve precisar de adicionar fontes manualmente quando a distribuição oficial o permitir.
- Validar a resolução e a instalação das dependências pelo instalador MGU, respeitar a política de qualificação e manter as dependências partilhadas sem duplicação. A exclusão da M_Tube da integração automática externa mantém-se.
