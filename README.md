# BinGo — Sistema ciberfísico para descarte de resíduos eletroeletrônicos

Criamos o BinGo para incentivar estudantes a descartar eletrônicos em pontos de coleta nas escolas. O aluno usa um totem para identificar o item e acompanhar o descarte. A proposta conecta essa experiência a missões, rankings por turma e recompensas.

**Aqui, descartar lixo é coisa de herói!** O [protótipo de 2025](https://github.com/marcocaparra/PrototipoBinGo) usava Arduino Uno e códigos digitados pelo aluno. Em 2026, passamos a desenvolver o controle local para Orange Pi, com câmera, acionamento de servos e registro centralizado no Supabase. Esta documentação descreve a branch `develop`.

## Como o descarte funciona

1. **Identificação.** A [interface do TotemEdge](Hardware/TotemEdge/frontend/) conduz a seleção de turma, a identificação por PIN e as orientações de segurança. A interface se comunica com a API local do totem.
2. **Captura e revisão.** O [serviço local em Python e FastAPI](Hardware/TotemEdge/backend/) coordena a sessão, solicita a foto e apresenta a classificação para confirmação ou correção. A [política de visão](Hardware/TotemEdge/backend/app/services/vision_policy.py) orienta o tratamento do resultado.
3. **Movimento.** O [controlador em C](Hardware/TotemEdge/controller/bingo_controller.c) usa PWM no Linux para comandar os servos das portas e escotilhas. O [simulador mecânico](Hardware/TotemEdge/backend/MECHANICAL_INTERNAL_V1.md) permite testar as transições sem movimentar o equipamento.
4. **Registro.** O [SQLite local](Hardware/TotemEdge/backend/app/storage.py) guarda o estado do ciclo e as operações pendentes. Se a resposta se perder, o totem pode reenviar o mesmo evento. A [Edge Function em TypeScript](Software/supabase/functions/register-deposit-v1/) encaminha o pedido ao PostgreSQL. A função de banco `register_deposit_v1` calcula a pontuação e devolve o recibo. Repetir o mesmo evento com os mesmos dados não deve gerar crédito em dobro.

## O que cada ambiente demonstra

| Ambiente | O que observar |
| --- | --- |
| Prévia visual | O [protótipo web](Software/apps/totem_ui/) permite percorrer as telas com câmera simulada. Os pontos exibidos nesse percurso são ilustrativos. |
| Simulação isolada | O [ambiente Docker](Hardware/TotemEdge/deploy/SIMULATION.md) testa o ciclo mecânico com SQLite próprio e sem acesso ao serviço central. |
| Homologação DEV | Com [autorização econômica explícita](Software/docs/totemedge-economic-dev.md), um ciclo simulado pode gravar depósitos e alterar saldos no Supabase de desenvolvimento. A opção vem desativada por padrão. |
| Equipamento físico | O [guia de instalação no Orange Pi](Hardware/TotemEdge/deploy/README.md) descreve as verificações de hardware. Nossa equipe relatou a montagem. A documentação desta branch ainda não comprova o ciclo completo no equipamento até a emissão do recibo. |

O [relatório anterior de pontuação](Software/docs/totemedge-scoring-integration-v1.md) registra uma fase em que a simulação não concedia créditos. A autorização posterior vale apenas para a homologação em DEV. Uma resposta positiva do serviço central, por si só, não confirma que a mecânica está pronta.

## Aplicações e serviços

| Componente | Responsabilidade |
| --- | --- |
| [Aplicativo Flutter](Software/mobile/bingo_app/) | Consulta de histórico, saldo, missões e ranking. O aplicativo orienta o aluno a usar o totem para descarte e resgate. |
| [Painel administrativo Angular](Software/apps/admin_web/) | Gestão de escolas, turmas, alunos e produtos, consulta de depósitos e acompanhamento de resgates. Há regras demonstrativas, como as de missões no painel. |
| [Supabase](Software/supabase/) | Autenticação, [migrações PostgreSQL](Software/supabase/migrations/), [Edge Functions em Deno](Software/supabase/functions/) e [testes SQL](Software/supabase/tests/). |
| [Backend FastAPI do MVP](Software/backend/) | Referência das regras e contratos anteriores à migração para o Supabase. O FastAPI do TotemEdge continua responsável pela operação local. |
| [BinGoVision](Hardware/BinGoVision/) | Protótipo de detecção com OpenCV e YOLOv8. O [fluxo de visão do TotemEdge](Hardware/TotemEdge/backend/app/services/vision.py) tem implementação própria. |
| [Simulador de totem](Software/apps/totem_simulator/) | Ferramenta de desenvolvimento que pode acessar serviços remotos. Para explorar somente as telas, use a prévia abaixo. |
| [Diário de Bordo](Software/tools/diario-bordo/) | Ferramenta interna da equipe para registrar atividades, com serviço e banco separados do produto. |

## Prévia local sem hardware

Com Git e Python 3 instalados, execute:

```bash
git clone --branch develop https://github.com/marcocaparra/BinGo.git
cd BinGo/Software
python -m http.server 8092 --bind 127.0.0.1
```

Abra o [totem com câmera simulada](http://127.0.0.1:8092/apps/totem_ui/?camera=simulated). Selecione **Toque para começar** e depois **Iniciar descarte**. Para conferir o roteiro de demonstração, consulte o [teste de navegação](Software/apps/totem_ui/tests/totem_flow.test.cjs). Encerre o servidor com Ctrl+C.

## Testes por componente

Execute cada bloco a partir da raiz do repositório, em um terminal separado.

**TotemEdge** · Use Python 3.12 ou superior e uv. Consulte o [guia do backend local](Hardware/TotemEdge/backend/README.md) para os perfis de execução e os [testes de câmera, recuperação e mecânica](Hardware/TotemEdge/backend/tests/).

```bash
cd Hardware/TotemEdge/backend
uv sync --locked
uv run --locked pytest -q
```

**Aplicativo** · O [workflow mobile](.github/workflows/mobile-ci.yml) usa Flutter 3.44.1. A [suíte de testes](Software/mobile/bingo_app/test/) cobre acesso, histórico e carteira, entre outros fluxos.

```bash
cd Software/mobile/bingo_app
flutter pub get
flutter analyze
flutter test
```

Para investigar uma falha de integração, consulte os [contratos entre totem, aplicativo e backend](Software/docs/data-contracts-totem-app-backend.md), o [modelo de dados](Software/docs/database-model.md) e o [guia do Supabase local](Software/docs/iniciar-supabase-local.md). Para reproduzir uma demonstração, registre se a câmera e a mecânica foram simuladas e se houve recibo central.

**Diário de Bordo** · Confira a [configuração do banco e do ambiente](Software/tools/diario-bordo/README.md) antes de iniciar. Com Java 21 e Node.js disponíveis, use dois terminais PowerShell a partir da raiz.

```powershell
cd Software/tools/diario-bordo/backend
.\mvnw.cmd spring-boot:run
```

```powershell
cd Software/tools/diario-bordo/frontend
npm install
npm run dev
```

## Contribuição

Crie uma branch `feature/`, `fix/` ou `docs/` a partir da `develop` atualizada. Use commits como `docs(repo): clarify totem setup` e abra um [Pull Request](.github/pull_request_template.md) para `develop` com os testes executados e as limitações observadas. Confira os checks e obtenha a revisão antes do merge. A exclusão da branch exige confirmação do responsável.

A `main` preserva a arquitetura legada para consulta. A branch `release/diario-bordo-v0` acompanha o Diário publicado. Alterações normais do Diário também começam em `develop`. Siga o [fluxo de contribuição](Software/docs/github-workflow.md) e mantenha credenciais, arquivos de ambiente, bancos locais, builds e evidências privadas fora do Git.

## Licença

[MIT](LICENSE) · Copyright © 2025 Marco Caparra.
