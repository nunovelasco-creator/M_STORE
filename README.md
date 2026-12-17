# M_STORE — catálogo central BMW MGU

<!-- M-DOCS:BEGIN -->
## Estado atual / Current status

> Secção gerada automaticamente a partir do código, releases e catálogo. Não implica validação física no MGU. As secções descritivas abaixo mantêm o histórico do projeto.

- **Última alteração na main:** [efe22d76](https://github.com/nunovelasco-creator/M_STORE/commit/efe22d76063685d5c0de43e5388b2d729008f789) — 2026-12-17
- **Código e histórico:** [Commits](https://github.com/nunovelasco-creator/M_STORE/commits/main) · [Releases](https://github.com/nunovelasco-creator/M_STORE/releases) · [Testes / Actions](https://github.com/nunovelasco-creator/M_STORE/actions)

### Catálogo M_STORE — estado publicado

| Aplicação / componente | Versão | Estado |
|---|---|---|
| Cluster renderer | 2.9.11 | Dependência |
| Cockpit+ FullView Companion | 1.1.0 | Dependência |
| M&#95;Tube Player | 1.2.0 | Dependência |
| M&#95;Tube SABR Player 1.0 | 1.0.0 | Dependência |
| Maps on cluster | 2.9.8 | Dependência |
| M&#95;edrive | 2.11.28 | Disponível no catálogo |
| M&#95;Tube V1.7.3 | 1.7.3 | Disponível no catálogo |
| M&#95;Tube V1.7.3 G | 1.7.3 | Disponível no catálogo |
| M&#95;Tube V1.6.11 PCM | 1.6.11 | Disponível no catálogo |
| M&#95;Tube V2.0 Alpha 3 | 2.0.3 | Disponível no catálogo |
| M&#95;Tube V2.0G Alpha 3 | 2.0.3 | Disponível no catálogo |
| M&#95;Redline | 2.1.28 | Disponível no catálogo |
| Maps on cluster | 0.7.1 | Disponível no catálogo |
| M&#95;HEALT | 2.28.16 | Disponível no catálogo |
| M&#95;FaultScanner | 2.15.15 | Disponível no catálogo |
| mgu-deploy | 0.8.47 | Dependência |
| mgu-python | 1.0.3 | Dependência |
| idrive7-renderd | 2.1.19 | Dependência |
| mgu-inputgate | 1.2.2 | Dependência |
| M&#95;Vision AI | — | Preparing release package |
| M&#95;Cockpit Plus | — | Withdrawn — V2.0 validation pending |

[Catálogo JSON](catalog.json) · [Estado da sincronização](status.json) · [Política upstream](UPSTREAM_POLICY.md) · [Canal de instalação](https://github.com/nunovelasco-creator/M_STORE/releases/tag/catalog)

### Histórico recente / Recent changes

- [efe22d76](https://github.com/nunovelasco-creator/M_STORE/commit/efe22d76063685d5c0de43e5388b2d729008f789) · 2026-12-17 — Sync verified public application catalogs
- [129af762](https://github.com/nunovelasco-creator/M_STORE/commit/129af762ff79ecc4ba44516204d30945fdc3f1b8) · 2026-12-16 — Sync verified public application catalogs
- [98cb2cca](https://github.com/nunovelasco-creator/M_STORE/commit/98cb2cca43d8883fabaaab40452fe3065a3b43e1) · 2026-12-16 — Request central catalog synchronization for M&#95;Redline 2.1.28
- [9dc2ef02](https://github.com/nunovelasco-creator/M_STORE/commit/9dc2ef023c12ce1349be4145cc388ecbf60e63c3) · 2026-12-16 — Sync verified public application catalogs
- [6c75824b](https://github.com/nunovelasco-creator/M_STORE/commit/6c75824b68421cc45de4dfe8025984fd0babc3e4) · 2026-12-16 — Fix verified catalog consistency and explicit app withdrawal
- [f31a3b3a](https://github.com/nunovelasco-creator/M_STORE/commit/f31a3b3a11f8daaf10b6fa207e1ebef371b070f2) · 2026-12-16 — Withdraw M&#95;Cockpit Plus from catalog sources pending V2.0 validation
- [c60ae7fb](https://github.com/nunovelasco-creator/M_STORE/commit/c60ae7fb4c2db6f708e5a8daecabdd43dd5e275c) · 2026-12-16 — Sync verified public application catalogs
- [75f3ca11](https://github.com/nunovelasco-creator/M_STORE/commit/75f3ca113827c047bbb465f3d8ecfa38e8c0201a) · 2026-12-16 — Use CI authentication for experimental catalog verification

<!-- M-DOCS:END -->

Fonte HTTPS para a MGU Store:

```
https://raw.githubusercontent.com/nunovelasco-creator/M_STORE/main/catalog.json
```

O endereço só fica disponível depois da primeira sincronização bem-sucedida. Em Actions → Synchronize M_STORE → Run workflow, selecionar main. O workflow também está configurado para correr a cada seis horas e após alterações às fontes/scripts.

## Fontes

- M_Tube: catálogo público de releases (obrigatório).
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
