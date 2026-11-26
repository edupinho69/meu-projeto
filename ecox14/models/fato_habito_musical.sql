select
    faixa_etaria_comparacao as faixa_etaria,
    count(*) as total_registros,
    avg("Hours per day") as media_horas_musica,
    avg(Anxiety) as media_ansiedade,
    avg(Depression) as media_depressao,
    avg(Insomnia) as media_insonia,
    avg(OCD) as media_toc,
    avg(indice_sofrimento_mental) as media_indice_sofrimento
from {{ source('prata', 'mxmh') }}
where faixa_etaria_comparacao is not null
group by faixa_etaria_comparacao
