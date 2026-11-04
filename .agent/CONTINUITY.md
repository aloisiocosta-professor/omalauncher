# Continuidade — OmalauncherOS

Atualizado em 2026-11-04, na tarefa de planejamento.

## Objetivo autorizado

Converter o fork Omalauncher em sistema Linux independente instalável no aparelho
atual, substituindo Android, com compilação no GitHub Actions. Meta adicional:
aplicativos Linux/experiência Omarchy, compatibilidade Android e expansão futura
para desktop, outras placas e cliente web. Último pedido: planejar o workflow
com as skills instaladas. Não confundir plano com autorização de erase/flash.

## Documentos e evidências

- Plano completo: `os/WORKFLOW.md`.
- Base de boot/CI: `os/README.md`, `.github/workflows/os.yml`.
- Hardware: `os/devices/lamu/README.md`.
- Coletor de leitura: `os/tools/collect-android.py`.
- Evidência bruta privada: `~/.cache/omalauncher-hardware/device.json`.
- Fork: https://github.com/aloisiocosta-professor/omalauncher

## Estado confirmado

Telefone identificado como moto g15/lamu/MT6769V/CB, Android15, kernel6.6.102.
Fontes de placa identificadas; não comprovada equivalência com firmware instalado.
ADB sem dispositivo autorizado na última consulta. Sem flash, desbloqueio ou
port Linux gráfico/hardware validado. Base Buildroot é para QEMU e não inclui
Arch/pacman ou a interface Omalauncher.

Actions https://github.com/aloisiocosta-professor/omalauncher/actions/runs/41830276333
estava `in_progress`, compilando kernel/rootfs. Confirmar novamente; não declarar
sucesso ou imagem disponível a partir desta nota. Sintaxe dos scripts/workflow
foi verificada anteriormente; boot ainda sem resultado observado.

## Decisões do plano

Separar boot mínimo Buildroot, adaptação de hardware, rootfs de uso diário,
shell Linux, Android container e instalação. Avaliar Arch ARM para proximidade
com Omarchy; decisão depende do hardware e dos pacotes. Não trocar o objetivo
por ROM Android sem decisão explícita. GPIO de fonte não é pinagem física.
Compatibilidade de apps é uma matriz de testes, não promessa universal.

## Próximas ações

P0: obter conclusão/logs da execução e corrigir falhas. P1: obter ADB autorizado,
SKU/lock/partições/firmware e plano de recuperação. Em paralelo lógico, pode-se
especificar runtime/renderer Linux em QEMU. Skills disponíveis não garantem
engines REA, acesso ao Android, instrumentos ou execução contínua entre chats.
