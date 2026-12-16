# M_STORE — catálogo central BMW MGU

<!-- M-DOCS:BEGIN -->
## Estado atual / Current status

> Secção gerada automaticamente a partir do código, releases e catálogo. Não implica validação física no MGU. As secções descritivas abaixo mantêm o histórico do projeto.

- **Última alteração na main:** [7cb5218b](https://github.com/nunovelasco-creator/M_STORE/commit/7cb5218b49348e8bc1b548675559e8041bc768f6) — 2026-12-16
- **Código e histórico:** [Commits](https://github.com/nunovelasco-creator/M_STORE/commits/main) · [Releases](https://github.com/nunovelasco-creator/M_STORE/releases) · [Testes / Actions](https://github.com/nunovelasco-creator/M_STORE/actions)

### Catálogo M_STORE — estado publicado

| Aplicação / componente | Versão | Estado |
|---|---|---|
| Cluster renderer | 2.9.11 | Dependência |
| Cockpit+ FullView Companion | 1.1.0 | Dependência |
| M&#95;Tube Player | 1.2.0 | Dependência |
| M&#95;Tube SABR Player 1.0 | 1.0.0 | Dependência |
| Maps on cluster | 2.9.8 | Dependência |
| M&#95;edrive | 2.11.26 | Disponível no catálogo |
| M&#95;Cockpit Plus | 1.4.3 | Disponível no catálogo |
| M&#95;Tube V1.7.3 | 1.7.3 | Disponível no catálogo |
| M&#95;Tube V1.7.3 G | 1.7.3 | Disponível no catálogo |
| M&#95;Tube V1.6.11 PCM | 1.6.11 | Disponível no catálogo |
| M&#95;Tube V2.0 Alpha 3 | 2.0.3 | Disponível no catálogo |
| M&#95;Tube V2.0G Alpha 3 | 2.0.3 | Disponível no catálogo |
| M&#95;Redline | 2.1.26 | Disponível no catálogo |
| Maps on cluster | 0.7.1 | Disponível no catálogo |
| M&#95;HEALT | 2.28.9 | Disponível no catálogo |
| M&#95;FaultScanner | 2.15.11 | Disponível no catálogo |
| mgu-deploy | 0.8.47 | Dependência |
| mgu-python | 1.0.3 | Dependência |
| idrive7-renderd | 2.1.19 | Dependência |
| mgu-inputgate | 1.2.2 | Dependência |
| M&#95;Vision AI | — | Preparing release package |

[Catálogo JSON](catalog.json) · [Estado da sincronização](status.json) · [Política upstream](UPSTREAM_POLICY.md) · [Canal de instalação](https://github.com/nunovelasco-creator/M_STORE/releases/tag/catalog)

### Histórico recente / Recent changes

- [7cb5218b](https://github.com/nunovelasco-creator/M_STORE/commit/7cb5218b49348e8bc1b548675559e8041bc768f6) · 2026-12-16 — Update experimental FaultScanner without changing renderer requirements
- [0a14a454](https://github.com/nunovelasco-creator/M_STORE/commit/0a14a4540be81dd756b9f5e5a4f9c8a29a0398bb) · 2026-12-16 — Synchronize M&#95;STORE with verified M&#95;FaultScanner 2.15.13 release
- [341f5087](https://github.com/nunovelasco-creator/M_STORE/commit/341f5087f3fa6b2d59cd1ec6a0c57259e462f497) · 2026-12-16 — Sync verified public application catalogs
- [dae74ff5](https://github.com/nunovelasco-creator/M_STORE/commit/dae74ff5db84e39be4a1d67c87b4ee81b850929a) · 2026-12-16 — Expose pinned experimental apps in main catalog without replacing stable entries
- [adcf830b](https://github.com/nunovelasco-creator/M_STORE/commit/adcf830b3591edae4a7434dd020b7e555ac261c7) · 2026-12-16 — Add pinned experimental catalog overlay for user-authorized parked testing
- [b8a082ab](https://github.com/nunovelasco-creator/M_STORE/commit/b8a082abe8e7d2a72bc6ebdd04bddb710bd3757e) · 2026-12-16 — Sync verified public application catalogs
- [0140e18d](https://github.com/nunovelasco-creator/M_STORE/commit/0140e18db47f6b1e1d23a955279ac672356ea35b) · 2026-12-16 — Guard catalog synchronization against concurrent documentation and report baseline build failures
- [3194db0d](https://github.com/nunovelasco-creator/M_STORE/commit/3194db0d220e1981f81f9364e0769b8253a009e1) · 2026-12-16 — Audit accepted upstreams regardless of GitHub fork status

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
