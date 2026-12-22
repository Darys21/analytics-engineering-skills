-- Dimension layer of the star schema. Natural keys are kept as the
-- dimension keys in this small example; dim_date adds an integer date_key
-- (yyyymmdd) as a conformed key for BI tools.

create table dim_date as
select distinct
    cast(strftime('%Y%m%d', service_date) as integer) as date_key,
    service_date,
    cast(strftime('%Y', service_date) as integer) as calendar_year,
    cast(strftime('%m', service_date) as integer) as calendar_month,
    cast(strftime('%d', service_date) as integer) as calendar_day,
    cast(strftime('%w', service_date) as integer) as weekday_number
from stg_train_movements;

create table dim_station as
select
    station_code,
    station_name,
    region
from raw_stations;

create table dim_locomotive as
select
    locomotive_id,
    traction_type,
    home_depot
from raw_locomotives;

create table dim_delay_cause as
select
    cause_code,
    cause_label
from raw_delay_causes;
