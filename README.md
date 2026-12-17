# M_STORE — catálogo central BMW MGU

<!-- M-DOCS:BEGIN -->
## Estado atual / Current status

> Secção gerada automaticamente a partir do código, releases e catálogo. Não implica validação física no MGU. As secções descritivas abaixo mantêm o histórico do projeto.

- **Última alteração na main:** [6f0b6dbb](https://github.com/nunovelasco-creator/M_STORE/commit/6f0b6dbb77e041baa41394505ac8d38eb411dcd1) — 2026-12-17
- **Código e histórico:** [Commits](https://github.com/nunovelasco-creator/M_STORE/commits/main) · [Releases](https://github.com/nunovelasco-creator/M_STORE/releases) · [Testes / Actions](https://github.com/nunovelasco-creator/M_STORE/actions)

### Catálogo M_STORE — estado publicado

| Aplicação / componente | Versão | Estado |
|---|---|---|
| Cluster renderer | 2.9.11 | Dependência |
| Cockpit+ FullView Companion | 1.1.0 | Dependência |
| M&#95;Tube Player | 1.2.0 | Dependência |
| M&#95;Tube SABR Player 1.0 | 1.0.0 | Dependência |
| Maps on cluster | 2.9.8 | Dependência |
| M&#95;Cluster | 0.19.12 | Disponível no catálogo |
| M&#95;edrive | 2.11.28 | Disponível no catálogo |
| M&#95;Tube V2.0 Alpha 3 | 2.0.3 | Disponível no catálogo |
| M&#95;Redline | 2.1.30 | Disponível no catálogo |
| Maps on cluster | 0.7.1 | Disponível no catálogo |
| M&#95;Service | 1.7.11 | Disponível no catálogo |
| M&#95;WarmUp | 1.12.14 | Disponível no catálogo |
| M&#95;HEALT | 2.28.16 | Disponível no catálogo |
| M&#95;FaultScanner | 2.15.15 | Disponível no catálogo |
| mgu-deploy | 0.8.47 | Dependência |
| mgu-python | 1.0.3 | Dependência |
| idrive7-renderd | 2.1.19 | Dependência |
| mgu-inputgate | 1.2.2 | Dependência |
| M&#95;Vision AI | — | Preparing release package |
| M&#95;Cockpit Plus | — | Withdrawn — V2.0 validation pending |
| M&#95;Dyno | — | Pending — independent repository and validated package |
| M&#95;signals | — | Pending — automated qualification and verified store mirror |

[Catálogo JSON](catalog.json) · [Estado da sincronização](status.json) · [Política upstream](UPSTREAM_POLICY.md) · [Canal de instalação](https://github.com/nunovelasco-creator/M_STORE/releases/tag/catalog)

### Histórico recente / Recent changes

- [6f0b6dbb](https://github.com/nunovelasco-creator/M_STORE/commit/6f0b6dbb77e041baa41394505ac8d38eb411dcd1) · 2026-12-17 — Include M&#95;LED in central upstream review
- [02e00330](https://github.com/nunovelasco-creator/M_STORE/commit/02e003301c40ec757e8998ab6d3116e81ee8b942) · 2026-12-17 — Register M&#95;LED independent source and pending installation entry
- [1a388623](https://github.com/nunovelasco-creator/M_STORE/commit/1a388623a9c763d4742f99bfbbd3b9490ae87b0a) · 2026-12-17 — Include M&#95;Dyno in central upstream conflict review
- [1633cfcd](https://github.com/nunovelasco-creator/M_STORE/commit/1633cfcd3affaf4cbfe023e344988af2c550c702) · 2026-12-17 — Enable M&#95;Dyno independent release source after qualification
- [52a7c3ff](https://github.com/nunovelasco-creator/M_STORE/commit/52a7c3ff2cb980b38b9285e97bccdec70983132d) · 2026-12-17 — Sync verified public application catalogs
- [23f5a1c2](https://github.com/nunovelasco-creator/M_STORE/commit/23f5a1c2aa4d75d235eca343f8faa4d1074c505a) · 2026-12-17 — Review exact M&#95;Cluster dependency reuse of published cluster-render 2.9.11
- [f98820e8](https://github.com/nunovelasco-creator/M_STORE/commit/f98820e8612202b9b0d7382a935eae6d97b5c6d0) · 2026-12-17 — Test exact renderer reuse, ownership preservation and rejection of unrelated conflicts
- [02b57491](https://github.com/nunovelasco-creator/M_STORE/commit/02b57491cfed9bba9df7bc973e55a8f823dcd699) · 2026-12-17 — Permit explicitly reviewed reuse of an already included renderer without replacing it

<!-- M-DOCS:END -->

Fonte HTTPS para a MGU Store:

```
https://raw.githubusercontent.com/nunovelasco-creator/M_STORE/main/catalog.json
```

O endereço só fica disponível depois da primeira sincronização bem-sucedida. Em Actions → Synchronize M_STORE → Run workflow, selecionar main. O workflow também está configurado para correr a cada seis horas e após alterações às fontes/scripts.

## M_Tube — versão estável de referência

**M_Tube V2.0 Alpha 3 (2.0.3)** é a única edição aprovada para distribuição na M_STORE desde 17 de dezembro de 2026, por decisão do proprietário.

- ID de instalação: `m_tube_v2` (BMW MGU ID7).
- Dependências próprias preservadas: M_Tube Player 1.2.0 e M_Tube SABR Player 1.0.
- V1.7.3, V1.7.3 G, V1.6.11 PCM e V2.0G Alpha 3 retiradas do catálogo; o código e o histórico de releases permanecem preservados no repositório de origem.
- A versão e o SHA256 dos pacotes aprovados estão fixados em [sources.json](sources.json). As sincronizações automáticas não devem reintroduzir as variantes retiradas nem substituir esta baseline sem aprovação expressa do proprietário.
- A designação de referência estável reflete a aprovação do proprietário; não equivale a uma certificação geral de compatibilidade física. Testar com o veículo parado.

[Repositório M_Tube](https://github.com/nunovelasco-creator/M_Tube) · [Catálogo de instalação](catalog.json)

## Fontes

- [M_Tube](https://github.com/nunovelasco-creator/M_Tube): distribuição fixada na edição V2.0 Alpha 3 (2.0.3) standard, com os pacotes e dependências verificados e fixados em `sources.json`.
- M_Vision AI: incluída quando publicar o seu catálogo de releases.
- M_Cockpit Plus: incluída quando publicar o seu catálogo e passar a revisão de conflitos de dependências.
- M_Hub é um gestor para Windows; não é incluído como app MGU.

A M_STORE não altera nem elimina os repositórios de origem. Copia os pacotes publicados e ícones verificados para releases de snapshot na própria M_STORE; o catálogo passa a apontar para essas cópias apenas após confirmação dos hashes. Os originais continuam disponíveis. As aplicações sem pacote elegível são apresentadas como pendentes, sem opção de instalação. Preserva versões, dependências, URLs públicas e SHA256, confrontando os metadados com os assets efetivamente publicados no GitHub e verificando os bytes transferidos. O catálogo não inclui automaticamente alphas fora do catálogo oficial. Mantém apenas IDs únicos. Se existirem versões divergentes de renderizadores e outros runtimes partilhados, a fonte posterior fica bloqueada até revisão. Não se escolhe automaticamente a versão mais alta de um runtime. Consulte status.json depois da primeira sincronização.

Se uma sincronização falhar, o catálogo anterior permanece disponível. A validação dos metadados não garante compatibilidade física. Manter as fontes base de dependências necessárias; não instalar versões concorrentes de cluster-render. Testar com o veículo parado.

Formato: [MGU Store — Publishing](https://github.com/robertnisipeanu/mgu-store/blob/main/docs/PUBLISHING.md).

## GitHub Releases channel and Cockpit+

The Releases source `nunovelasco-creator/M_STORE` now receives a floating `catalog` release after successful verified mirroring. The HTTPS catalog remains supported. The exact M_Tube minimum `cluster-render 0.8.24` and M_Cockpit Plus minimum `2.9.11` are allowed to be listed together only when the verified 2.9.11 tool is present. This is a catalog exception, not evidence of runtime compatibility. Installing Cockpit+ may upgrade the shared renderer and affect other applications. Test parked and do not run both custom overlays at once until validated. Other version conflicts remain blocked.

## M_Redline

The sync workflow builds the SDK-free M_Redline 2.1.26 package from pinned [source](https://github.com/nunovelasco-creator/M_Redline/tree/5472b791f2b18d9bc9c38fc104301a12f31db47e), publishes a dedicated package release, verifies asset hashes and mirrors it into the central catalog. It retains the original `redline` identity; do not install both Redline sources together. The catalog matches the existing `idrive7-renderd` minimum 2.1.19; no renderer is bundled or modified. Physical HUD behavior is experimental and must be tested parked.

## M_WarmUp — integração pendente

Aplicação de origem: [Warm-Up / idrive7-apps](https://github.com/cauliflowermossgrape/idrive7-apps/tree/main/apps/warmup), licença MIT. Versão de referência observada: **1.12.13**, [SHA upstream 24afb646](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/warmup) (ainda não aceite para distribuição). ID original `warmup`; requisito declarado `idrive7-renderd >= 2.1.15`; origem declara ID7/ID8, canal M_STORE inicialmente ID7. A versão independente deve preservar funcionalidades, histórico e créditos e aplicar a política upstream, incluindo testes, documentação e verificação de coexistência do runtime. O [repositório independente M_WarmUp](https://github.com/nunovelasco-creator/M_WarmUp) já contém a base original, ícone próprio e workflow de integração a cada 12 horas. Versão inicial 1.12.14; o catálogo só disponibiliza instalação após publicação e verificação do pacote. Não adicionar o upstream integral como fonte de instalação.

## M_Service — integração e sincronização

Aplicação de origem: [Service / idrive7-apps](https://github.com/cauliflowermossgrape/idrive7-apps/tree/main/apps/service), licença MIT. Referência observada: **1.7.9**, [SHA upstream 24afb646](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/service), ainda não aceite para distribuição. ID original `service`; requisito `idrive7-renderd >= 2.1.15`; origem declara ID7/ID8, canal inicial M_STORE ID7. Preservar código funcional, histórico e créditos; adaptar nome e ícone e aplicar [política upstream](UPSTREAM_POLICY.md), incluindo verificações de 12 em 12 horas, testes, documentação e publicação após validação. O [repositório independente M_Service](https://github.com/nunovelasco-creator/M_Service) contém os 12 JavaScript originais, confirmados por hash, com nome e ícone de 140 × 140 e margem transparente. Versão local 1.7.10; sincronização upstream às 06:27 e 18:27 UTC, com bloqueio de conflitos, testes e publicação condicionada. [Primeira execução](https://github.com/nunovelasco-creator/M_Service/actions/runs/50028895361). Fonte independente registada; instalação apenas após publicação e validação dos hashes pela M_STORE. Não adicionar o upstream integral como fonte de instalação.

## M_Dyno — primeira publicação em qualificação

Aplicação de origem: [Virtual Dyno / idrive7-apps](https://github.com/cauliflowermossgrape/idrive7-apps/tree/main/apps/dyno), licença MIT. Referência observada: **1.7.0**, [SHA upstream 24afb646](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/dyno), ainda não aceite para distribuição. ID original `dyno`; requisito declarado `idrive7-renderd >= 2.1.15`; origem declara ID7/ID8, canal inicial M_STORE ID7. Preservar código funcional, histórico e créditos; adaptar nome e ícone e aplicar [política upstream](UPSTREAM_POLICY.md), incluindo verificações de 12 em 12 horas, testes, documentação e publicação após validação. As curvas são estimativas e não substituem um dinamómetro físico; ensaios de aceleração apenas em ambiente controlado e apropriado. O [repositório independente M_Dyno](https://github.com/nunovelasco-creator/M_Dyno) está configurado com versão local 1.7.1, ícone próprio, sincronismo de 12 em 12 horas e publicação condicionada aos testes. A primeira release necessita de validação; não adicionar o upstream integral como fonte de instalação.

## M_Cluster — integração pendente

Origem oficial: [Cluster Themes / bimmer-lab/apps](https://github.com/bimmer-lab/apps/tree/main/apps/cluster_themes), MIT. Baseline de referência: **0.19.11**, [SHA bfecc14c](https://github.com/bimmer-lab/apps/tree/bfecc14c23053159a461fe39f8977fa9686d66bf/apps/cluster_themes); primeira distribuição M prevista 0.19.12, ainda não publicada. ID original `cluster_themes`. [Repositório independente M_Cluster](https://github.com/nunovelasco-creator/M_Cluster) criado, com [ícone aprovado](https://github.com/nunovelasco-creator/M_Cluster/blob/main/branding/icon.png) e [workflow de qualificação](https://github.com/nunovelasco-creator/M_Cluster/actions), a cada 12 horas (00:23 e 12:23 UTC). Preservar temas, menu, sinais, créditos e funcionalidades originais, incluindo Off para repor o quadrante BMW. Apenas a aplicação Cluster Themes, sem incluir HUD Widgets. O catálogo central lê o catálogo de releases do repositório independente quando este existir. A geração SDK-free, validação de layouts, comparação funcional e verificação do runtime cluster-render 2.9.11 são condições para publicação; primeira execução e teste físico no G31 ainda não confirmados.
