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
