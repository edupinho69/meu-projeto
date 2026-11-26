{{ config(materialized='view') }}

select
    d.faixa_etaria,
    p.total_registros as registros_pratica,
    p.media_batimentos,
    p.media_pressao,
    p.media_estresse,
    p.media_foco,
    p.media_desempenho,
    h.total_registros as registros_habitos,
    h.media_horas_musica,
    h.media_ansiedade,
    h.media_depressao,
    h.media_insonia,
    h.media_toc,
    h.media_indice_sofrimento
from {{ ref('dim_faixa_etaria') }} d
left join {{ ref('fato_pratica_musical') }} p using (faixa_etaria)
left join {{ ref('fato_habito_musical') }} h using (faixa_etaria)
