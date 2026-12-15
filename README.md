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
