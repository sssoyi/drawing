-- 도안 나눔 페이지 행동 로그
-- Supabase 프로젝트를 만든 뒤 SQL Editor 에 통째로 붙여넣고 Run 하세요.
--
-- 사람을 알아보는 정보는 안 담습니다. session 은 브라우저마다 하나씩 주는
-- 무작위 글자라, 누구인지는 알 수 없고 '같은 사람이 다시 왔다' 만 알 수 있습니다.

create table if not exists public.events (
  id      bigserial primary key,
  at      timestamptz not null default now(),
  session text not null,          -- 브라우저마다 하나. 사람 정보 아님
  visit   int,                    -- 이 브라우저의 몇 번째 방문인지
  name    text not null,          -- open | sheet | sheet_all | video | video_all | share | insta | leave
  sheet   text,                   -- 받은 도안 이름
  seconds int,                    -- 페이지에 머문 시간 (leave)
  scroll  int,                    -- 가장 아래까지 본 비율 % (leave)
  sheets  int,                    -- 그 방문에 받은 도안 수 (leave)
  device  text,                   -- phone | tablet | desktop
  ref     text,                   -- 어디서 왔나: instagram | kakao | direct | ...
  w int, h int
);

create index if not exists events_at_idx   on public.events (at desc);
create index if not exists events_name_idx on public.events (name);

alter table public.events enable row level security;

-- 페이지는 "쓰기만" 할 수 있습니다. 읽기 정책이 없으므로 페이지에 박힌 키로는
-- 아무도 기록을 못 읽습니다. 보는 건 Supabase 에 로그인한 소희님만.
drop policy if exists "anon can insert" on public.events;
create policy "anon can insert" on public.events
  for insert to anon with check (true);


-- ── 자주 볼 것들 ──────────────────────────────────────────────

-- 하루에 몇 명이 왔고, 그중 몇 명이 실제로 도안을 받았나
create or replace view public.v_daily as
select (at at time zone 'Asia/Seoul')::date as 날짜,
       count(distinct session) filter (where name='open')                as 방문자,
       count(distinct session) filter (where name in ('sheet','sheet_all')) as 받은사람,
       round(100.0 * count(distinct session) filter (where name in ('sheet','sheet_all'))
             / nullif(count(distinct session) filter (where name='open'),0)) as 받은비율
from public.events
group by 1
order by 1 desc;

-- 어떤 도안이 인기인가
create or replace view public.v_sheets as
select sheet,
       count(*)                  as 받은횟수,
       count(distinct session)   as 받은사람
from public.events
where name='sheet' and sheet is not null
group by sheet
order by 받은횟수 desc;

-- 어디서 들어오나
create or replace view public.v_ref as
select coalesce(ref,'알수없음') as 유입경로,
       count(distinct session)  as 방문자
from public.events
where name='open'
group by 1
order by 방문자 desc;

-- 얼마나 머물다 가나 / 어디까지 내려보나
create or replace view public.v_engage as
select case when seconds is null then '알수없음'
            when seconds <  10 then '바로 나감 (10초 미만)'
            when seconds <  60 then '훑어봄 (10초~1분)'
            when seconds < 300 then '제대로 봄 (1~5분)'
            else '오래 머묾 (5분+)' end as 머문시간,
       count(*)                as 사람수,
       round(avg(scroll))      as 평균스크롤,
       round(avg(sheets),1)    as 평균받은장수
from public.events
where name='leave'
group by 1
order by 사람수 desc;

-- 무슨 버튼을 누르나
create or replace view public.v_actions as
select name as 행동, count(*) as 횟수, count(distinct session) as 사람수
from public.events
where name <> 'open' and name <> 'leave'
group by 1
order by 횟수 desc;
