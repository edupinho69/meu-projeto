select faixa_etaria, count(*)
from {{ ref('fato_habito_musical') }}
group by faixa_etaria
having count(*) > 1
