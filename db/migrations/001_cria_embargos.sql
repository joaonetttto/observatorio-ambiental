CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS coletas (
    id BIGSERIAL PRIMARY KEY,
    fonte TEXT NOT NULL,
    iniciada_em TIMESTAMPTZ NOT NULL DEFAULT now(),
    finalizada_em TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'em_andamento',
    registros_lidos INTEGER NOT NULL DEFAULT 0,
    registros_gravados INTEGER NOT NULL DEFAULT 0,
    erro TEXT
);

CREATE TABLE IF NOT EXISTS embargos (
    seq_tad BIGINT PRIMARY KEY,
    num_tad TEXT,
    ser_tad TEXT,
    status_formulario TEXT,
    cancelado BOOLEAN NOT NULL DEFAULT FALSE,
    data_embargo DATE,
    data_embargo_invalida BOOLEAN NOT NULL DEFAULT FALSE,
    nome_embargado TEXT,
    documento_embargado TEXT,
    tipo_documento TEXT CHECK (tipo_documento IN ('CPF', 'CNPJ')),
    cod_municipio TEXT,
    municipio TEXT,
    uf CHAR(2),
    area_embargada_ha NUMERIC(14, 4),
    geom geometry(Geometry, 4326),
    desembargado BOOLEAN NOT NULL DEFAULT FALSE,
    data_desembargo DATE,
    seq_auto_infracao BIGINT,
    num_auto_infracao TEXT,
    atualizado_na_fonte TIMESTAMP,
    coleta_id BIGINT REFERENCES coletas (id),
    criado_em TIMESTAMPTZ NOT NULL DEFAULT now(),
    atualizado_em TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_embargos_documento ON embargos (documento_embargado);
CREATE INDEX IF NOT EXISTS idx_embargos_uf ON embargos (uf);
CREATE INDEX IF NOT EXISTS idx_embargos_data ON embargos (data_embargo);
CREATE INDEX IF NOT EXISTS idx_embargos_geom ON embargos USING GIST (geom);