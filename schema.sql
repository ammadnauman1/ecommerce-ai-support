create extension if not exists vector;
create extension if not exists pgcrypto;

create table if not exists stores (
  id uuid primary key default gen_random_uuid(),
  name text,
  platform text not null check (platform in ('shopify','woocommerce','bigcommerce')),
  domain text not null,
  credentials_enc text not null,
  webhook_secret text,
  created_at timestamptz default now(),
  unique (platform, domain)
);

create table if not exists chunks (
  id bigserial primary key,
  store_id uuid not null references stores(id) on delete cascade,
  source_type text not null,
  source_id text not null,
  content text not null,
  metadata jsonb default '{}',
  embedding vector(1536) not null,
  fts tsvector generated always as (to_tsvector('simple', content)) stored
);
create index if not exists chunks_src_idx on chunks (store_id, source_type, source_id);
create index if not exists chunks_vec_idx on chunks using hnsw (embedding vector_cosine_ops);
create index if not exists chunks_fts_idx on chunks using gin (fts);

create table if not exists conversations (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references stores(id) on delete cascade,
  escalated boolean default false,
  escalation_reason text,
  resolved boolean default false,
  created_at timestamptz default now()
);

create table if not exists messages (
  id bigserial primary key,
  conversation_id uuid not null references conversations(id) on delete cascade,
  role text not null,
  content text not null,
  top_score real,
  created_at timestamptz default now()
);
create index if not exists messages_conv_idx on messages (conversation_id, id);

create table if not exists events (
  id bigserial primary key,
  store_id uuid not null references stores(id) on delete cascade,
  conversation_id uuid,
  type text not null,
  created_at timestamptz default now()
);
