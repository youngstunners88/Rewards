-- Teacher accounts: one private row per signed-in teacher.
-- Paste into Supabase → SQL Editor → Run (or `supabase db push`).

create table public.classrooms (
  user_id       uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  data          jsonb not null check (jsonb_typeof(data) = 'object' and octet_length(data::text) < 4000000),
  previous_data jsonb,                       -- one step back, for support/recovery
  revision      bigint not null default 1,
  updated_at    timestamptz not null default now()
);

-- Row level security: a teacher can only ever reach their own row.
alter table public.classrooms enable row level security;
create policy "teachers read their own classroom"   on public.classrooms for select to authenticated using ((select auth.uid()) = user_id);
create policy "teachers create their own classroom" on public.classrooms for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "teachers update their own classroom" on public.classrooms for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

revoke all on public.classrooms from anon, authenticated;
grant select, insert, update on public.classrooms to authenticated;

-- Save only if the caller has seen the latest copy. Returns the new revision,
-- or null when another device saved first (the app then merges and retries).
create function public.save_classroom(p_data jsonb, p_revision bigint)
returns bigint language plpgsql security invoker set search_path = '' as $$
declare new_revision bigint;
begin
  if p_revision = 0 then
    insert into public.classrooms (user_id, data) values ((select auth.uid()), p_data)
    on conflict (user_id) do nothing
    returning revision into new_revision;
  else
    update public.classrooms
       set previous_data = data, data = p_data, revision = revision + 1, updated_at = now()
     where user_id = (select auth.uid()) and revision = p_revision
    returning revision into new_revision;
  end if;
  return new_revision;
end $$;

-- Lets a teacher erase their account and, through the cascade, all their data.
create function public.delete_my_account()
returns void language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;

revoke execute on function public.save_classroom(jsonb, bigint) from public, anon;
revoke execute on function public.delete_my_account() from public, anon;
grant execute on function public.save_classroom(jsonb, bigint) to authenticated;
grant execute on function public.delete_my_account() to authenticated;
