-- Fact layer. Grain: exactly one row per valid train movement
-- (movement_id is the degenerate key). Measures are additive:
-- delay_minutes sums safely across every dimension, and is_on_time
-- (delay of 5 minutes or less) sums to the on-time movement count.

create table fact_train_movement as
select
    movement.movement_id,
    movement.train_no,
    dim_date.date_key,
    movement.station_code,
    movement.locomotive_id,
    movement.cause_code,
    movement.delay_minutes,
    case
        when movement.delay_minutes <= 5 then 1
        else 0
    end as is_on_time
from stg_train_movements as movement
inner join dim_date
    on dim_date.service_date = movement.service_date;
