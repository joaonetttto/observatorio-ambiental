ALTER TABLE embargos
    ADD COLUMN IF NOT EXISTS ativo BOOLEAN
    GENERATED ALWAYS AS (
        COALESCE(status_formulario = 'Lavrado', FALSE)
        AND NOT cancelado
        AND NOT desembargado
    ) STORED;

CREATE INDEX IF NOT EXISTS idx_embargos_ativos_documento
    ON embargos (documento_embargado) WHERE ativo;