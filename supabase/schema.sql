-- Release Board: one row per finished play. Run once, in the Supabase SQL editor.
-- Same columns as data/plays.csv (storage.FIELDS). Nothing here identifies a player.

create table if not exists public.plays (
  play_id          text primary key,           -- random, made by the app
  ts_utc           text not null,              -- finish time to the minute, e.g. 2026-11-30T15:22Z
  app_version      text,
  lang             text,                       -- en | pt
  src              text,                       -- link tag: poster, whatsapp, ig, class, ...
  "group"          text,                       -- engineer | driver | pedestrian | regulator
  group_rule       text,                       -- which rule or classifier gave the group
  a1 text, a2 text, a3 text, a4 text, a5 text, -- Poll 1 section A: background option keys
  b1 smallint, b2 smallint, b3 smallint, b4 smallint, b5 smallint,   -- section B: 1-5 agreement
  b6 smallint, b7 smallint, b8 smallint, b9 smallint, b10 smallint,
  r1_decision text, r1_evidence text,          -- evidence picks are stored as "id1|id2"
  r2_decision text, r2_evidence text,
  r3_decision text, r3_evidence text,
  final_decision   text,
  final_condition  text,
  seconds          integer,
  created_at       timestamptz not null default now()
);

-- Row-level security: the app may add plays and read them back (for "how others voted"),
-- nothing else. Its key lives only in the app's server-side secrets, never in a browser.
alter table public.plays enable row level security;

drop policy if exists "app adds plays" on public.plays;
create policy "app adds plays" on public.plays for insert to anon with check (true);

drop policy if exists "app reads plays" on public.plays;
create policy "app reads plays" on public.plays for select to anon using (true);

grant select, insert on table public.plays to anon;
grant all on table public.plays to service_role;
