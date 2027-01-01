# Observatório Ambiental

Plataforma de dados abertos que coleta, organiza e analisa embargos, multas e desmatamento no Brasil, com checagem de risco ambiental de fornecedores (compliance ESG).

> Status: em desenvolvimento.

## Fontes de dados

- IBAMA (dados abertos): embargos e autos de infração
- MapBiomas Alerta: desmatamento
- Receita Federal (CNPJ): identificação de empresas

## Stack planejada

- Pipeline e API: Python, FastAPI
- Banco: PostgreSQL (Neon)
- Frontend: Next.js, Tailwind CSS
- Deploy: Render (API) e Vercel (site)
- Testes e CI: pytest, GitHub Actions

## Estrutura

- `backend/`: pipeline de coleta e API
- `frontend/`: dashboard
- `db/migrations/`: SQL versionado
- `docs/`: documentação

## Limitações

Serão documentadas ao longo do projeto.

## Licença

MIT