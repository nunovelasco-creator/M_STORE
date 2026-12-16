# M_STORE — catálogo central BMW MGU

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

The sync workflow builds the SDK-free M_Redline 2.1.25 package from pinned [source](https://github.com/nunovelasco-creator/M_Redline/tree/adec2128e163221a6e121443d51294b987f4cf35), publishes a dedicated package release, verifies asset hashes and mirrors it into the central catalog. It retains the original `redline` identity; do not install both Redline sources together. The catalog matches the existing `idrive7-renderd` minimum 2.1.19; no renderer is bundled or modified. Physical HUD behavior is experimental and must be tested parked.
