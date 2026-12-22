-- Staging layer: type the raw movements and quarantine dirty rows.
-- Grain of stg_train_movements: one row per VALID train movement.
-- Grain of quarantine_train_movements: one row per rejected source row,
-- with the first failing rule as quarantine_reason. Nothing is dropped
-- silently: source rows = staging rows + quarantine rows.

create table classified_train_movements as
with ranked as (
    select
        movement_id,
        train_no,
        service_date,
        station_code,
        locomotive_id,
        delay_minutes,
        cause_code,
        row_number() over (
            partition by movement_id
            order by rowid
        ) as duplicate_rank
    from raw_train_movements
)
select
    ranked.movement_id,
    ranked.train_no,
    ranked.service_date,
    ranked.station_code,
    ranked.locomotive_id,
    ranked.delay_minutes,
    ranked.cause_code,
    case
        when ranked.duplicate_rank > 1 then 'duplicate_movement_id'
        when date(ranked.service_date) is null then 'invalid_service_date'
        when cast(ranked.delay_minutes as integer) < 0 then 'negative_delay'
        when station.station_code is null then 'orphan_station_code'
        when locomotive.locomotive_id is null then 'orphan_locomotive_id'
        when cause.cause_code is null then 'orphan_cause_code'
    end as quarantine_reason
from ranked
left join raw_stations as station
    on station.station_code = ranked.station_code
left join raw_locomotives as locomotive
    on locomotive.locomotive_id = ranked.locomotive_id
left join raw_delay_causes as cause
    on cause.cause_code = ranked.cause_code;

create table stg_train_movements as
select
    movement_id,
    train_no,
    date(service_date) as service_date,
    station_code,
    locomotive_id,
    cast(delay_minutes as integer) as delay_minutes,
    cause_code
from classified_train_movements
where quarantine_reason is null;

create table quarantine_train_movements as
select
    movement_id,
    train_no,
    service_date,
    station_code,
    locomotive_id,
    delay_minutes,
    cause_code,
    quarantine_reason
from classified_train_movements
where quarantine_reason is not null;
