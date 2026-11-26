select
    faixa_etaria_comparacao as faixa_etaria,
    count(*) as total_registros,
    avg(Heart_Rate) as media_batimentos,
    avg(Blood_Pressure) as media_pressao,
    avg(Stress_Level) as media_estresse,
    avg(Focus_Time) as media_foco,
    avg(Performance_Score) as media_desempenho
from {{ source('prata', 'musica') }}
where faixa_etaria_comparacao is not null
group by faixa_etaria_comparacao
