-- Optional: shared like counts. Paste into Supabase > SQL Editor > Run (once).
create table public.kk_likes (story text primary key, likes int not null default 0);
alter table public.kk_likes enable row level security;
revoke all on public.kk_likes from anon, authenticated;
grant select on public.kk_likes to anon;
create policy "read likes" on public.kk_likes for select to anon using (true);

create function public.kk_like(story_id text) returns int
language sql security definer set search_path = '' as $$
  insert into public.kk_likes as k (story, likes) values (left(story_id, 60), 1)
  on conflict (story) do update set likes = k.likes + 1
  returns k.likes;
$$;
revoke all on function public.kk_like(text) from public;
grant execute on function public.kk_like(text) to anon;
