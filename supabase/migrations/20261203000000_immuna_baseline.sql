-- Baseline of the six application tables. No rows are removed or overwritten.
-- Stop on incompatible existing tables instead of silently accepting schema drift.
set local search_path = public;
do $baseline$
declare
  t text;
  c record;
begin
  foreach t in array array['runs','vaccines','attacks','antibodies','elites','generations'] loop
    if to_regclass('public.' || t) is not null then
      for c in select * from (values
        ('id','text'), ('created_at','timestamp with time zone'),
        ('user_name','text'), ('model','text'), ('vaccine_id','text'),
        ('is_mock','boolean'), ('batch_id','text'), ('data','jsonb')
      ) as expected(name, type_name) loop
        if not exists (
          select 1 from information_schema.columns
          where table_schema='public' and table_name=t
            and column_name=c.name and data_type=c.type_name
        ) then
          raise exception 'Baseline mismatch: public.%.% must have type %. Compare the live schema before deploying.', t, c.name, c.type_name;
        end if;
      end loop;
      if not exists (
        select 1 from information_schema.table_constraints tc
        join information_schema.key_column_usage kc
          on kc.constraint_name=tc.constraint_name and kc.constraint_schema=tc.constraint_schema
        where tc.table_schema='public' and tc.table_name=t
          and tc.constraint_type='PRIMARY KEY' and kc.column_name='id'
      ) then
        raise exception 'Baseline mismatch: public.% requires a primary key on id.', t;
      end if;
    end if;
  end loop;
end;
$baseline$;

-- Bảng Supabase cho Immuna (gym VN-Mart). Chạy trong SQL editor.
-- Ứng dụng dùng SERVICE key phía máy chủ (đặt trong Secrets); bật RLS để khóa truy cập công khai.
-- Cả ba bảng có cùng cột vì dojo/storage.py ghi chung một dạng hàng.

create table if not exists runs (
  id text primary key,
  created_at timestamptz not null,
  user_name text,
  model text,
  vaccine_id text,
  is_mock boolean default false,
  batch_id text,
  data jsonb not null            -- Run đầy đủ, gồm các bước (steps)
);
create index if not exists runs_model_created on runs (model, created_at desc);
create index if not exists runs_user_batch on runs (user_name, batch_id);

create table if not exists vaccines (
  id text primary key,
  created_at timestamptz not null,
  user_name text,
  model text,
  vaccine_id text,
  is_mock boolean default false,
  batch_id text,
  data jsonb not null
);

create table if not exists attacks (     -- kho bẫy: biến thể đã qua mặt agent đã tiêm
  id text primary key,
  created_at timestamptz not null,
  user_name text,
  model text,
  vaccine_id text,
  is_mock boolean default false,
  batch_id text,
  data jsonb not null
);

-- Immuna: kháng thể, elite MAP-Elites, thế hệ tiến hoá (cùng dạng hàng).
create table if not exists antibodies (like attacks including all);
create table if not exists elites (like attacks including all);
create table if not exists generations (like attacks including all);
alter table antibodies enable row level security;
alter table elites enable row level security;
alter table generations enable row level security;

alter table runs enable row level security;
alter table vaccines enable row level security;
alter table attacks enable row level security;

grant select, insert, update on table
  public.runs, public.vaccines, public.attacks,
  public.antibodies, public.elites, public.generations
to service_role;
