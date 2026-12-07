-- Demo payment gateway and the 3% service fee, from the "Temporary Demo Payment Gateway" guide.
-- Projects that already ran setup.sql: run only this file in the SQL editor.
-- payment_mode starts as 'paystack', so demo_pay is refused. Only on a project used for demonstrations, switch it on:
--   update public.settings set value = '"demo"' where key = 'payment_mode';
-- Never on a project that takes real payments: in demo mode any signed in student could mark their own bed as paid.

insert into public.settings values ('service_fee_rate', '0.03'), ('payment_mode', '"paystack"') on conflict (key) do nothing;

alter table public.payments
  add column hostel_fee_ghs  numeric(10,2),
  add column service_fee_ghs numeric(10,2) not null default 0,
  add column is_demo         boolean not null default false;
alter table public.invoices
  add column service_fee_ghs numeric(10,2) not null default 0,
  add column is_demo         boolean not null default false;

-- The one place an amount is worked out: hostel fee + 3% service fee, processing fee 0
create function public.price_quote(p_hostel_fee numeric) returns jsonb
language sql stable security definer set search_path = public as $$
  with f as (select p_hostel_fee as fee, round(p_hostel_fee * setting_text('service_fee_rate')::numeric, 2) as svc)
  select jsonb_build_object('hostel_fee', fee, 'service_fee', svc, 'processing_fee', 0, 'total', fee + svc) from f
$$;

create or replace function public.start_payment(p_student uuid, p_reference text, p_purpose text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare a applications; u upgrades; fee numeric; q jsonb; bed text; email text;
begin
  select * into a from applications where student = p_student and academic_year = setting_text('academic_year') for update;
  if a.id is null then perform fail('RR_NO_APPLICATION', 'Submit your hostel application first.'); end if;
  if p_purpose = 'booking' then
    if a.status <> 'reserved' or a.reserved_until < now() then perform fail('RR_NOT_RESERVED', 'Reserve a bed before you pay.'); end if;
    if a.terms_accepted_at is null then perform fail('RR_TERMS', 'Accept the hostel policy and terms first.'); end if;
    select price_ghs into fee from room_types where id = a.type_id; bed := a.bed_id;
  else
    select * into u from upgrades where application_id = a.id and status = 'approved' and reserved_until > now() order by id desc limit 1;
    if u.id is null then perform fail('RR_NO_UPGRADE', 'There is no approved upgrade to pay for.'); end if;
    select n.price_ghs - o.price_ghs into fee from room_types n, room_types o where n.id = u.to_type and o.id = a.type_id; bed := u.bed_id;
  end if;
  if fee is null or fee <= 0 then perform fail('RR_NOTHING_TO_PAY', 'There is nothing to pay.'); end if;
  q := price_quote(fee);
  insert into payments (application_id, purpose, bed_id, hostel_fee_ghs, service_fee_ghs, amount_ghs, is_demo, reference)
  values (a.id, p_purpose, bed, fee, (q ->> 'service_fee')::numeric, (q ->> 'total')::numeric, p_reference like 'DEMO-%', p_reference);
  select p.email into email from profiles p where p.id = p_student;
  return jsonb_build_object('application', a.id, 'amount_pesewas', ((q ->> 'total')::numeric * 100)::bigint, 'email', email, 'bed', bed, 'breakdown', q);
end $$;

-- Every invoice copies its fee split and demo flag from its payment; demo invoices are numbered DEMO-INV-...
create function public.invoice_from_payment() returns trigger
language plpgsql security definer set search_path = public as $$
declare pay payments;
begin
  select * into pay from payments where id = new.payment_id;
  new.service_fee_ghs := coalesce(pay.service_fee_ghs, 0);
  new.is_demo := pay.is_demo;
  if pay.is_demo then new.no := 'DEMO-' || new.no; end if;
  return new;
end $$;
create trigger invoices_from_payment before insert on public.invoices for each row execute function public.invoice_from_payment();

-- The demo gateway: records every attempt, success or failure. Never asks for card or mobile money details.
-- Success goes through the same confirm_payment as Paystack, so the rules are identical.
create function public.demo_pay(p_outcome text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare ref text := 'DEMO-' || upper(substr(md5(gen_random_uuid()::text), 1, 12)); pay payments; inv text;
begin
  if setting_text('payment_mode') <> 'demo' then perform fail('RR_NOT_DEMO', 'Demo payments are switched off. Pay with Paystack.'); end if;
  if p_outcome not in ('success', 'failure') then perform fail('RR_BAD_OUTCOME', 'Choose success or failure.'); end if;
  perform start_payment(auth.uid(), ref, 'booking');
  select * into pay from payments where reference = ref;
  if p_outcome = 'failure' then
    update payments set status = 'failed', raw = '{"demo": true, "reason": "Simulated failure"}' where id = pay.id;
    perform audit('payment.demo_failed', jsonb_build_object('ref', ref));
    return jsonb_build_object('success', false, 'paymentStatus', 'DEMO_FAILED', 'message', 'DEMO FAILED: Your booking remains unpaid. Please try again.',
                              'reference', ref, 'breakdown', price_quote(pay.hostel_fee_ghs));
  end if;
  inv := confirm_payment(ref, (pay.amount_ghs * 100)::bigint, 'demo', now(), '{"demo": true}');
  return jsonb_build_object('success', true, 'paymentStatus', 'DEMO_SUCCESS', 'message', 'DEMO SUCCESS: Your bed is ready.',
                            'reference', ref, 'invoiceNumber', inv, 'breakdown', price_quote(pay.hostel_fee_ghs));
end $$;

revoke execute on function public.price_quote(numeric), public.demo_pay(text), public.invoice_from_payment() from public, anon, authenticated;
grant execute on function public.price_quote(numeric) to anon, authenticated;
grant execute on function public.demo_pay(text) to authenticated;
grant execute on all functions in schema public to service_role;
