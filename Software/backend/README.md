# BinGo Backend V1

Backend FastAPI responsável pelas regras críticas do BinGo V1: autenticação por contexto, depósitos idempotentes, antifraude, resgates transacionais, entrega por admin, auditoria e status operacional de máquinas.

## O que está sendo modelado

O backend é a camada central de escrita crítica entre:

- Totem Touch
- Edge local offline-first
- Admin Lite Web
- App mobile de consulta
- Postgres/Supabase

Escritas sensíveis sempre passam por esta API. Leituras simples podem ser expostas via outra camada no futuro.

## Impacto no banco

Além das tabelas já existentes, esta implementação assume uma migration de suporte para:

- `school_settings`: limites e políticas operacionais por escola
- `admins.password_hash`: autenticação segura de admin
- `machines.api_key_hash`: credencial técnica por máquina/edge
- `rewards.status`: disponibilidade administrativa explícita

Esses ajustes evitam deixar antifraude, auth e disponibilidade “soltos” no client.

## Estratégia de autenticação

- `student`: autenticação customizada com `school_id + class_id + student_id + pin`, retornando JWT curta
- `admin_school` / `bingo_admin`: login por `email + password`, também retornando JWT
- `edge_service`: `X-Machine-Id + X-Api-Key`, validados contra hash persistido na máquina

## Estrutura

```text
backend/
  src/
    app/
      api/
        routes/
        schemas/
      config/
    domain/
      auth/
      students/
      deposits/
      rewards/
      redemptions/
      machines/
      audit/
    infra/
      auth/
      crypto/
      db/
      repositories/
    shared/
      constants/
      errors/
      utils/
  tests/
  Dockerfile
```

## Rodando localmente

Para o passo a passo completo de ligar o banco local do Supabase, aplicar a seed e testar o Totem Simulator, veja `../docs/iniciar-supabase-local.md`.

Com Supabase local:

```bash
supabase start

cd backend
pip install -e .[dev]

$env:BINGO_DATABASE_URL="postgresql://postgres:postgres@127.0.0.1:54322/postgres"
$env:BINGO_JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(32))"

uvicorn app.main:app --host 0.0.0.0 --port 8000
pytest
```

Com Docker Compose na raiz do projeto, o `backend-dev` tambem usa o banco local do Supabase:

```bash
supabase start
export BINGO_JWT_SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
docker compose up -d backend-dev
```

O backend normaliza URLs `postgresql://` e `postgres://` para o driver `psycopg`, então a URL copiada do Supabase pode ser usada sem trocar manualmente o scheme para `postgresql+psycopg://`.

## Variáveis de ambiente

Defina `BINGO_JWT_SECRET` com pelo menos 32 caracteres aleatórios por ambiente. Os comandos acima geram uma chave local temporária. Ao trocar a chave, faça login novamente. Em produção, injete um valor persistente pelo gerenciador de segredos e mantenha os seeds e contas de demonstração restritos ao ambiente local.

```env
BINGO_DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:54322/postgres
BINGO_API_PREFIX=/v1
BINGO_TOKEN_TTL_MINUTES=30
```

Exemplo para Supabase local:

```env
BINGO_DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:54322/postgres
```
