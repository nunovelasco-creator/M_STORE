# M_STORE — Política obrigatória de integração upstream

Decisão do proprietário, 16 de dezembro de 2026. Aplicável a todas as aplicações MGU da M_STORE, atuais e futuras, com origem externa. A M_Tube é expressamente excluída da integração automática externa.

- Registar origem oficial, branch e SHA aceite; manter histórico e atribuições/licenças. Padrão definitivo: um repositório independente por aplicação, com upstream explicitamente registado e sincronização por snapshot/overlay ou integração de três vias. Novas aplicações não exigem fork nativo. Preservar repositórios, históricos, releases e URLs existentes, incluindo forks nativos legados; aplicar-lhes o mesmo mecanismo de integração, sem os eliminar ou recriar. Atualizações de outros contribuidores só entram a partir de upstreams aprovados e após validação; não importar código arbitrário de forks externos.
- Verificar a origem a cada 12 horas (cron UTC com dois horários separados por 12 horas). Integrar automaticamente apenas alterações compatíveis, mediante comparação de três vias, ou overlay reaplicado com âncoras verificadas. Nunca forçar merges nem substituir personalizações locais.
- Preservar nome, ícone, design, funcionalidades próprias, IDs, configurações, avisos e segurança de diagnóstico. Bloquear alterações sobrepostas, dependências ou runtimes não qualificados. Não importar workflows externos automaticamente.
- Executar testes originais e locais, validar compilação, pacote sem SDK proprietário, versão nova, hashes, dependências e compatibilidade. Separar execução de código externo de credenciais de publicação. Manter releases anteriores e impedir downgrade. Testes automatizados não substituem validação física com veículo parado.
- Publicar automaticamente na M_STORE quando todas as validações aplicáveis passarem. O catálogo central mantém a última versão elegível se uma atualização falhar.
- Registar conflitos e falhas com app, SHA original, ficheiros afetados, logs e ligação para a execução/issue; alertar o proprietário no chat de acompanhamento do ChatGPT através da tarefa agendada. A deteção depende da cadência de monitorização, não é uma notificação instantânea por webhook.
- Antes de ativar cada nova aplicação com upstream: configurar workflow, baseline, testes de regressão, regras de preservação, publicação e inclusão no catálogo e auditoria central; confirmar primeira execução e atualizar a monitorização do ChatGPT quando necessário.

## M_Tube — versão final congelada (18-12-2026)

- A aplicação anteriormente denominada M_Tube V2.0 Alpha 3 passa a ser apresentada como M_Tube, versão final estável aprovada pelo proprietário. A distribuição central mantém o pacote 2.0.5, ID `m_tube_v2`, SHA-256 `0528027cef5529497a9b0d90fe4107aaf7567a33788f36e2f0b677820f12d897` e o ícone atualmente publicados, sem recompilação ou alteração de código.
- Manter o pacote e os componentes dedicados M_Tube Player 1.2.0 e M_Tube SABR Player 1.0.0 congelados. Monitorização de dependências é permitida, mas alterações à distribuição congelada, ao ícone, ao código, aos componentes dedicados e ao contrato de dependências exigem autorização expressa do proprietário. Preservar histórico e variantes retiradas; a aprovação não constitui certificação independente de todas as configurações MGU.

## Documentação e página principal — regra permanente

- Cada aplicação, incluindo M_Tube e novos forks, deve possuir `.github/workflows/docs-sync.yml` na main desde a criação. Atualizar a secção gerida do README após alterações à main e publicações; verificar também de hora a hora para abranger commits/releases feitos com GITHUB_TOKEN.
- Mostrar separadamente a versão do código, as releases publicadas e o catálogo efetivamente disponível. A página principal da M_STORE deve listar aplicações e dependências com as versões e estados do catálogo real, incluindo as pendentes.
- Preservar documentação técnica, créditos, licenças, galerias e instruções. Atualizar a descrição funcional, manuais, exemplos e imagens quando a implementação muda; não inventar funcionalidades nem indicar testes físicos como concluídos. A secção automática é factual e não substitui esta revisão editorial.
- A automação documental não pode modificar código de aplicação, pacotes, configuração de segurança ou o catálogo; commits concorrentes devem ser rejeitados sem force-push. Não copiar dados de cofres privados para documentação pública.

- Cada fork/adaptação deve ainda ter `upstream-docs.yml`: copiar automaticamente a documentação original (descrições, instruções, imagens e licença), com origem e SHA explícitos, e identificar as nossas alterações específicas no topo do README. A documentação da base aceite deve ficar distinguida das novidades upstream ainda não integradas. Preservar créditos, avisos e as instruções próprias de instalação pela M_STORE. A M_Tube mantém documentação própria.

## Dependências externas — atualização contínua obrigatória

- Inventariar todas as dependências diretas e transitivas das aplicações atuais e futuras, incluindo componentes auxiliares, runtimes e serviços partilhados. Registar ID, origem oficial aprovada, versão instalada/publicada, restrições de compatibilidade, SHA e hashes dos artefactos.
- Verificar novas releases das dependências a cada 12 horas, independentemente de existirem alterações nas aplicações consumidoras. Incluir dependências da M_Tube nesta monitorização sem integrar automaticamente código externo na própria M_Tube.
- Qualificar cada nova versão em candidato isolado: verificar proveniência, integridade, compatibilidade MGU ID7, requisitos transitivos e testes de regressão de todas as aplicações consumidoras. Não atualizar cegamente para latest nem reduzir requisitos mínimos sem revisão.
- Publicar automaticamente dependências e aplicações compatíveis no catálogo apenas após validação aplicável, em ordem de dependências e com resolução consistente do conjunto. Preservar versões elegíveis anteriores e possibilidade de rollback; bloquear atualizações incompatíveis e reportar causa, versões, consumidores e links de execução na auditoria central.
- Atualizar manifestos, referências do catálogo e documentação quando necessário, sem alterar funcionalidades ou personalizações locais. Não avançar referências aceites antes da qualificação; manter separadas as versões disponíveis upstream e as efetivamente distribuídas.

## English-only README policy

All project README files, generated README sections, descriptions, status tables, captions, and installation instructions maintained by M repositories must be written exclusively in English. Automated documentation jobs must use English labels and descriptions. Preserve original upstream attribution, license files and archival source documents without modification; link to those originals where necessary. Do not reintroduce bilingual or Portuguese README content.
