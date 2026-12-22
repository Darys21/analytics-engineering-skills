-- KPI layer: one summary row plus delay minutes by cause.
-- Metric contract (see README): on-time means delay_minutes <= 5,
-- averages are over valid movements only, quarantine is excluded
-- from every KPI but always reported next to it. Staging guarantees
-- delay_minutes is never null; coalesce keeps that explicit.

create view kpi_summary as
select
    count(*) as valid_movements,
    sum(coalesce(delay_minutes, 0)) as total_delay_minutes,
    round(avg(delay_minutes), 2) as avg_delay_minutes,
    sum(coalesce(is_on_time, 0)) as on_time_movements,
    round(
        100.0 * sum(coalesce(is_on_time, 0)) / count(*),
        1
    ) as on_time_pct,
    max(coalesce(delay_minutes, 0)) as max_delay_minutes
from fact_train_movement;

create view kpi_delay_by_cause as
with totals as (
    select sum(coalesce(delay_minutes, 0)) as total_delay_minutes
    from fact_train_movement
)
select
    fact.cause_code,
    cause.cause_label,
    count(*) as movements,
    sum(coalesce(fact.delay_minutes, 0)) as delay_minutes,
    round(
        100.0 * sum(coalesce(fact.delay_minutes, 0))
        / totals.total_delay_minutes,
        1
    ) as delay_share_pct
from fact_train_movement as fact
inner join dim_delay_cause as cause
    on cause.cause_code = fact.cause_code
cross join totals
group by
    fact.cause_code,
    cause.cause_label,
    totals.total_delay_minutes;
