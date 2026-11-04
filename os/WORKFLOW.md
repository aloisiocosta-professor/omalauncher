# Workflow para alcançar o OmalauncherOS

Plano de execução, versão 1 — 2026-11-04. Não representa funcionalidades já
implementadas nem autorização para apagar ou desbloquear o aparelho.

## Objetivo e definição de conclusão

Criar um sistema operacional Linux independente que inicialize diretamente no
Motorola moto g15 (`lamu`), substitua o Android instalado por um processo guiado
e recuperável e ofereça a experiência Omalauncher, aplicações Linux e um ambiente
de compatibilidade Android. Gerar imagens pelo GitHub Actions. Expandir depois
para desktop e placas embarcadas selecionadas; a edição web será um cliente da
experiência e dos serviços, não uma imagem de boot.

O produto estará pronto para instalação somente quando uma imagem específica
para o SKU tiver sido compilada, verificada e testada fisicamente, com recuperação
comprovada e uma matriz pública do que funciona. Compatibilidade Android será
declarada por testes concretos, nunca como garantia universal de APKs.

## Estado verificado nesta sessão

- Fork: `aloisiocosta-professor/omalauncher`; base do plano: commit `ae975b3`.
- Identidade obtida pelas APIs Android: moto g15, `lamu`, MT6769V/CB, plataforma
  mt6768, ARM64, Android 15, kernel 6.6.102. Detalhes em
  [devices/lamu/README.md](devices/lamu/README.md).
- Fontes públicos de kernel, módulos, DTS e configuração de boot localizados;
  correspondência exata com o firmware instalado ainda não comprovada.
- `.github/workflows/os.yml` compila a base Buildroot para QEMU ARM64 e prevê
  teste de boot. A execução [41830276333](https://github.com/aloisiocosta-professor/omalauncher/actions/runs/41830276333)
  ainda estava `in_progress`, na compilação, ao consultar este plano. Portanto
  não há conclusão de boot bem-sucedido nesta verificação.
- ADB continua sem aparelho autorizado. Sem mapa real de partições, estado do
  bootloader ou confirmação dos componentes efetivamente montados.
- Não existe port gráfico Linux, imagem validada para o telefone ou instalador.
- As skills foram instaladas; isso não instalou engines REA nem instrumentos
  físicos. A investigação anterior foi de APIs e fontes, não decompilação.

## Arquitetura proposta e decisões pendentes

1. **Boot inicial:** manter Buildroot como raiz mínima de diagnóstico. Sua imagem
   atual não fornece uma distribuição Arch/Omarchy nem um gerenciador `pacman`.
2. **Hardware:** partir do kernel/BSP específico do fabricante e avaliar sua
   utilização por userspace Linux. Preferir drivers com interfaces Linux nativas;
   quando necessários, avaliar integração de HAL/Bionic/libhybris por subsistema.
   Existência de fontes LineageOS não comprova viabilidade de Linux independente.
3. **Sistema de uso diário:** avaliar Arch Linux ARM/glibc com `pacman` após o
   boot mínimo. Confirmar manutenção, pacotes e integração do Omarchy. Se a base
   não atender ao hardware, registrar alternativas e decidir antes de migrar.
4. **Interface:** extrair contratos portáveis para o OWL e seus recursos.
   `owl/` já usa Kotlin/JVM; o renderer e a interface Compose Android precisam
   de implementação Linux. Prototipar uma sessão Wayland nativa, inicialmente
   sobre compositor existente; escolher stack após medir integração e memória.
5. **Android:** avaliar Waydroid ARM64 depois de Linux gráfico funcional.
   Kernel, Binder, memória compartilhada, gráficos e integração com o BSP são
   pré-requisitos a comprovar. Conteinerização não fornece drivers ausentes.
6. **Distribuição:** distinguir artefatos de desenvolvimento, candidatos testados
   e releases assinadas. Uma compilação para QEMU nunca será oferecida ao flasher
   como imagem para `lamu`.

O reaproveitamento de componentes Android de baixo nível não significa manter o
Android como sistema principal. Se somente uma ROM Android personalizada for
viável, apresentar essa opção explicitamente: ela altera o objetivo e não será
tratada silenciosamente como Linux independente.

## Etapas, dependências e critérios de avanço

| Etapa | Trabalho e entregável | Evidência para avançar |
|---|---|---|
| P0 — Baseline de CI | Acompanhar a execução existente, obter logs, corrigir falhas e repetir quando necessário; guardar kernel, rootfs, revisões, configuração e hashes | Actions concluído com sucesso e log de boot do kernel/rootfs produzidos; não apenas compilação |
| P1 — Acesso e recuperação | Autorizar ADB; executar o coletor de leitura; determinar SKU, lock, slot, partições e restauração stock correspondente; obter firmware com origem e hashes | Inventário do exemplar, caminho de recuperação documentado e compatibilidade do firmware verificada; campos ausentes permanecem desconhecidos |
| P2 — Engenharia reversa dirigida | Relacionar DTB/DTBO e módulos do firmware com fontes; identificar variantes de display/touch, armazenamento, energia, USB e conectividade; investigar binários somente onde faltar informação | Matriz componente → driver → firmware → interface → evidência → lacuna; documentação de ABI/configuração e licenças |
| P3 — Kernel e boot mínimo no aparelho | Fixar toolchain e todas as revisões; produzir kernel/módulos/DTs e initramfs de diagnóstico; testar boot temporário se houver mecanismo realmente suportado | Log físico até userspace Linux, armazenamento inicialmente somente leitura e retorno ao sistema/recovery conhecido; se boot temporário não existir, revisão específica antes de qualquer escrita |
| P4 — Hardware essencial | Validar armazenamento, USB, carga, bateria, sensores térmicos, tela e touch; depois Wi-Fi/Bluetooth, áudio e suspensão; tratar modem/câmera/GPS/NFC/biometria separadamente | Testes físicos por subsistema; proteção térmica e carga corretas; reinício e recuperação repetidos; lacunas explicitadas |
| P5 — Shell Omalauncher Linux | Prototipar renderer, temas, grade, toque, teclado virtual, terminal e ações OWL; medir RAM/CPU e renderização | Sessão gráfica nativa em QEMU/desktop e depois no aparelho; widgets reais, entrada e janelas funcionais, incluindo cenários de falha |
| P6 — Linux/Omarchy | Integrar rootfs de uso diário e seleção revisada de pacotes; validar pacman, terminal, apps ARM64 e temas; adaptar ferramentas específicas do Omarchy | Instalação/atualização de pacotes e apps selecionados testadas; consumo adequado à RAM do aparelho; sem tratar suporte ARM genérico como suporte à placa |
| P7 — Compatibilidade Android | Prova de conceito Waydroid, IPC, rede, armazenamento e ciclo de vida; integração com shell e permissões | APKs de teste ARM64 executados; isolamento e acesso a dados verificados; matriz de gráficos, áudio, notificações e periféricos; limites de apps bancários/DRM/serviços documentados |
| P8 — Instalador e atualizações | Criar preflight, validação de modelo/imagem, backup, recuperação, escrita controlada, primeiro boot e atualização com rollback | Ensaios de imagem errada, SKU errado, falha de energia, perda de USB, download corrompido e interrupção de atualização em ambiente apropriado; instalação física bem-sucedida no alvo |
| P9 — Release e expansão | Publicar release por dispositivo e guia curto; ampliar para x86_64 e outra placa ARM64 selecionada; estudar cliente web | Artefatos assinados, hashes, componentes/licenças e testes publicados; cada novo hardware tem seu próprio perfil e validação |

Dependências principais: P0 → P3; P1 → P2 → P3 → P4. O protótipo gráfico P5
pode avançar em QEMU enquanto P1–P4 aguardam acesso físico. P6 depende da prova
de hardware essencial; P7 depende de P4–P6. P8 só permite instalação após os
critérios necessários de hardware, recuperação e produto terem passado. P9
publica somente as capacidades efetivamente testadas.

Se P1 demonstrar bloqueio de bootloader sem rota suportada para este firmware,
a instalação no telefone fica impedida. Continuar o trabalho possível em QEMU
e registrar opções, sem fazer downgrade, explorar vulnerabilidades ou alterar
partições para contornar a descoberta. Exploração de bootloader, se algum dia
for proposta, constitui trabalho separado com riscos e autorização próprios.

## Organização do GitHub Actions

Evoluir o workflow existente em tarefas separadas, sem prometer que todas já
existem:

- **Verificação de mudanças:** lint, compilação e testes proporcionais dos
  componentes alterados; conservar o CI Android do upstream durante a extração.
- **QEMU:** kernel/rootfs ARM64, boot, OWL e posteriormente sessão gráfica.
  Adicionar x86_64 quando o shell estiver portável.
- **Dispositivo:** workflow manual com perfil permitido `lamu`, lock completo
  de fontes/toolchains e manifesto de firmware. Não aceitar nome livre de placa
  interpolado em comandos. Medir espaço e duração antes de escolher runner.
- **Integração física:** executar apenas em equipamento de laboratório dedicado
  quando disponível; nenhum PR externo recebe acesso a aparelho ou segredos.
- **Release:** promover somente uma combinação de commit e artefatos aprovada
  pelos testes; manter builds reproduzíveis como meta verificável, distinguindo
  fontes fixadas de uma reprodução bit a bit efetivamente comprovada.

Registrar logs de falha com os artefatos úteis, limitar retenção e separar dados
locais do telefone dos logs públicos. Cache acelera download, mas não substitui
verificação de integridade. Fixar actions e componentes externos por revisão,
usar permissões mínimas e separar chaves de assinatura do fluxo de PRs.
Builds grandes do BSP/Android podem exigir runners com mais recursos; não
contratar recursos pagos nem registrar runners persistentes automaticamente.

## Segurança e experiência de instalação

A aplicação de `sharp-edges` prioriza estes requisitos de projeto, ainda não
implementados:

- Manifesto de imagem com família, SKU permitido, formato de boot, partições,
  versão, tamanho e hashes; identificação desconhecida ou incompatível bloqueia
  a escrita. Não usar codinome ou arquitetura como única prova de compatibilidade.
- Interface identifica o aparelho, explica o que será apagado e oferece backup
  e restauração antes da confirmação da operação concreta. Backup de dados e
  material de restauração de firmware são itens distintos.
- Sem `force` como caminho normal; erro de checksum/assinatura, tamanho, modelo
  ou versão não continua silenciosamente. Downgrade e rollback de versão do
  firmware requerem análise do mecanismo anti-rollback do aparelho.
- Imagem de desenvolvimento sem senha root é exclusiva do ambiente de teste.
  Releases exigem usuário sem privilégios administrativos por padrão, permissões
  mínimas, isolamento das ações OWL e fronteiras claras para o ambiente Android.
- Escolher mecanismo real de atualização/recuperação após mapear a placa. A/B
  no Android original não garante rollback funcional do novo sistema.
- Nenhuma instalação final é aprovada só por teste em emulador. Custódia de
  chaves, assinatura, licenças de blobs, recuperação e testes do dispositivo
  são condições da publicação de imagem instalável.

## Uso das skills ao longo do trabalho

| Skill instalada | Aplicação delimitada |
|---|---|
| persistent-workflow | Objetivo, decisões, evidências, bloqueios e retomada entre sessões |
| reverse-engineer-anything | Aquisição/inspeção de artefatos explícitos em P2; verificar engine disponível e preservar hashes; usar ferramentas normais para fontes |
| binary-analysis-patterns | Apoio à interpretação de assembly/ABI quando houver binário e ferramenta apropriados |
| embedded-systems | Restrições elétricas, energia e barramentos; referências de MCU não substituem documentação de kernel/BSP Linux |
| sharp-edges | Formatos de imagem, preflight, erros, permissões e defaults do instalador/atualizador |
| differential-review | Revisão de segurança de diffs sensíveis em kernel, parser, instalador, ações OWL e CI |
| security-best-practices | Componentes Python/JS/Go suportados, quando implementados ou revisados; não fingir cobertura específica de Kotlin/C |
| security-threat-model | Modelagem dedicada de boot/atualização, OWL, container Android e credenciais, quando a arquitetura estiver definida |
| supply-chain-risk-auditor | Somente dependências npm/PyPI/Go que existirem; kernel, blobs, Gradle e pacman precisam de inventário e verificações próprios |
| protocol-reverse-engineering | Traces fornecidos e problemas concretos de protocolo em P4/P7; captura ativa não é consequência automática do plano |
| hybrid-cloud-networking | Somente se houver conectividade real entre laboratório e infraestrutura; não adicionar VPN/cloud ao produto sem necessidade |

Este documento planeja onde aplicar as skills. Não afirma que todas foram
executadas, nem constitui auditoria ou threat model finalizado.

## Próxima execução e acompanhamento

1. Resolver P0: obter resultado do job atual e corrigir falhas com base no log.
2. Preparar P1: o coletor já existe em `tools/collect-android.py`; autorizar ADB
   exige interação do usuário no Android. Ler somente dados necessários.
3. Sem depender de ADB, especificar os contratos do runtime OWL Linux e realizar
   a prova de conceito do renderer, mantendo a escolha de stack revisável.

Retomar por `.agent/CONTINUITY.md`, conferir git/Actions e atualizar resultados
somente após observá-los. A execução local não é um agente permanentemente ativo:
Actions continua os jobs enviados, mas não substitui testes físicos ou decisões.
Não há prazo confiável para o port antes de comprovar P1–P4.

## Fontes primárias consultadas

- [Waydroid — requisitos de kernel](https://docs.waydro.id/debugging/getting-essential-information): Binder e ashmem ou memfd.
- [Waydroid — instalação](https://docs.waydro.id/usage/install-on-desktops): integração de sessão gráfica e distribuição.
- [Sailfish — adaptação de hardware](https://docs.sailfishos.org/Tools/Hardware_Adaptation_Development_Kit/): BSP, HAL e libhybris; referência de arquitetura, sem comprovar suporte a lamu.
- [Omarchy — pacotes aarch64](https://github.com/omacom/omarchy/blob/quattro/install/omarchy-aarch64.packages): verificar revisão e compatibilidade dos pacotes antes de integrar.
- [GitHub — runners maiores](https://docs.github.com/en/actions/reference/runners/larger-runners): opções de recursos a avaliar para builds grandes.
- [Evidências do aparelho e fontes fixadas](devices/lamu/README.md).
