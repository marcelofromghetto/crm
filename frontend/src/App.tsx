import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { api, Client, ensureCsrf, Payment, Session, User } from './api';

const rub = (value: string | number) => new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(Number(value));
const localDate = (date: string) => new Intl.DateTimeFormat('ru-RU', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date(date));

type Overview = { income: string; week_start: string; week_end: string };
export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [clients, setClients] = useState<Client[]>([]);
  const [sessions, setSessions] = useState<Session[]>([]);
  const [payments, setPayments] = useState<Payment[]>([]);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'schedule' | 'clients' | 'payments'>('overview');
  const [activeTab, setActiveTab] = useState<'overview' | 'schedule' | 'clients' | 'payments'>('overview');

  const refresh = useCallback(async () => {
    const [me, cs, ss, ps, income] = await Promise.all([
      api<User>('/api/auth/me/'), api<Client[]>('/api/clients/'), api<Session[]>('/api/sessions/'),
      api<Payment[]>('/api/payments/'), api<Overview>('/api/payments/weekly-income/'),
    ]);
    setUser(me); setClients(cs); setSessions(ss); setPayments(ps); setOverview(income);
  }, []);
  useEffect(() => { refresh().catch(() => setUser(null)); }, [refresh]);

  async function login(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError('');
    const form = new FormData(event.currentTarget);
    try { await ensureCsrf(); await api('/api/auth/login/', { method: 'POST', body: JSON.stringify({ username: form.get('username'), password: form.get('password') }) }); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : 'Не удалось войти'); }
    finally { setBusy(false); }
  }
  async function addClient(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const target = event.currentTarget; const form = new FormData(target);
    try { await api('/api/clients/', { method: 'POST', body: JSON.stringify({ full_name: form.get('full_name'), email: form.get('email'), phone: form.get('phone') || '' }) }); target.reset(); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : 'Не удалось сохранить клиента'); }
  }
  async function addSession(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const target = event.currentTarget; const form = new FormData(target);
    try { await api('/api/sessions/', { method: 'POST', body: JSON.stringify({ client: Number(form.get('client')), starts_at: new Date(String(form.get('starts_at'))).toISOString(), duration_minutes: Number(form.get('duration_minutes')), title: form.get('title'), fee: form.get('fee') }) }); target.reset(); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : 'Не удалось сохранить встречу'); }
  }
  async function markPaid(payment: Payment) {
    try { await api(`/api/payments/${payment.id}/`, { method: 'PATCH', body: JSON.stringify({ status: 'paid', paid_at: new Date().toISOString().slice(0, 10) }) }); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : 'Не удалось обновить оплату'); }
  }
  async function changeRole(role: 'psychologist' | 'tutor') { try { await api('/api/auth/role/', { method: 'POST', body: JSON.stringify({ role }) }); setUser((current) => current ? { ...current, profile: { ...current.profile, role } } : current); } catch (e) { setError(e instanceof Error ? e.message : 'Не удалось изменить режим'); } }
  async function logout() { await api('/api/auth/logout/', { method: 'POST', body: '{}' }); setUser(null); }

  if (!user) return <main className="login-wrap"><form className="login card" onSubmit={login}><Brand /><h1>Войти в Практику</h1><p>Используйте аккаунт, созданный в Django.</p><label>Логин<input name="username" autoComplete="username" required /></label><label>Пароль<input name="password" type="password" autoComplete="current-password" required /></label>{error && <p className="error">{error}</p>}<button className="primary" disabled={busy}>{busy ? 'Входим…' : 'Войти'}</button></form></main>;

  const tutor = user.profile.role === 'tutor';
  const todaySessions = sessions.filter((s) => new Date(s.starts_at).toDateString() === new Date().toDateString()).length;
  const pending = payments.filter((p) => p.status === 'pending');
  return <div className="app-shell"><aside className="sidebar"><Brand /><label className="role">Режим работы<select value={user.profile.role} onChange={(event) => changeRole(event.target.value as 'psychologist' | 'tutor')}><option value="psychologist">Психолог</option><option value="tutor">Репетитор</option></select></label><nav>{([{ id: 'overview', label: 'Обзор' }, { id: 'schedule', label: 'Расписание' }, { id: 'clients', label: tutor ? 'Ученики' : 'Клиенты' }, { id: 'payments', label: 'Оплаты' }] as const).map((item) => <button key={item.id} type="button" className={activeTab === item.id ? 'active' : ''} onClick={() => setActiveTab(item.id)}>{item.label}</button>)}</nav><div className="sidebar-bottom"><span>{user.username}</span><button className="text-button" onClick={logout}>Выйти</button></div></aside>
    <main className="content"><header><div><p className="eyebrow">Рабочее пространство</p><h1>{({ overview: 'Добро пожаловать', schedule: 'Расписание', clients: tutor ? 'Ученики' : 'Клиенты', payments: 'Оплаты' })[activeTab]}</h1></div><div className="date-label">{new Intl.DateTimeFormat('ru-RU', { dateStyle: 'full' }).format(new Date())}</div></header>
      {error && <div className="notice" role="alert">{error}<button onClick={() => setError('')}>×</button></div>}
      <section className="metrics" style={{ display: activeTab === 'overview' ? 'grid' : 'none' }}><article className="card income"><span>Доход за неделю</span><strong>{overview ? rub(overview.income) : '—'}</strong><small>Только полученные оплаты · с {overview?.week_start ?? '—'} по {overview?.week_end ?? '—'}</small></article><article className="card metric"><span>Встреч сегодня</span><strong>{todaySessions}</strong></article><article className="card metric"><span>Ожидают оплаты</span><strong>{rub(pending.reduce((sum, p) => sum + Number(p.amount), 0))}</strong><small>{pending.length} платежа</small></article></section>
      <div className="columns"><section className="card panel" id="clients" style={{ display: activeTab === 'overview' || activeTab === 'clients' ? 'block' : 'none' }}><div className="panel-title"><div><h2>{tutor ? 'Ученики' : 'Клиенты'}</h2><p>Ваш список клиентов</p></div></div><form className="inline-form" onSubmit={addClient}><input name="full_name" placeholder="Имя клиента" required /><input name="email" type="email" placeholder="Email (необязательно)" /><button className="primary">Добавить</button></form><div className="list">{clients.map((client) => <div className="list-row" key={client.id}><div className="avatar">{client.full_name.split(' ').map((part) => part[0]).slice(0, 2).join('').toUpperCase()}</div><div><b>{client.full_name}</b><small>{client.email || client.phone || 'Нет контакта'}</small></div></div>)}{clients.length === 0 && <p className="muted">Клиентов пока нет</p>}</div></section>
      <section className="card panel" id="schedule" style={{ display: activeTab === 'overview' || activeTab === 'schedule' ? 'block' : 'none' }}><div className="panel-title"><div><h2>Ближайшие встречи</h2><p>{sessions.length} в расписании</p></div></div><form className="stack-form" onSubmit={addSession}><select name="client" required defaultValue=""><option value="" disabled>Выберите клиента</option>{clients.map((c) => <option value={c.id} key={c.id}>{c.full_name}</option>)}</select><input name="title" placeholder={tutor ? 'Предмет или тема' : 'Тема встречи'} required /><input name="starts_at" type="datetime-local" required /><div className="form-row"><input name="duration_minutes" type="number" min="15" step="5" defaultValue="50" aria-label="Длительность, минут" /><input name="fee" type="number" min="0" step="100" placeholder="Стоимость, ₽" required /></div><button className="primary">Добавить встречу</button></form><div className="list">{sessions.slice(0, 5).map((session) => <div className="list-row" key={session.id}><div className="time-pill">{new Date(session.starts_at).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })}</div><div><b>{session.client_name}</b><small>{localDate(session.starts_at)} · {session.title}</small></div></div>)}{sessions.length === 0 && <p className="muted">Встреч пока нет</p>}</div></section></div>
      <section className="card panel" id="payments" style={{ display: activeTab === 'overview' || activeTab === 'payments' ? 'block' : 'none' }}><div className="panel-title"><div><h2>Оплаты</h2><p>Отметьте поступившие платежи — доход обновится автоматически</p></div></div><div className="list">{payments.slice(0, 8).map((payment) => <div className="list-row payment-row" key={payment.id}><div><b>{payment.client_name}</b><small>{payment.status === 'paid' ? `Оплачено ${payment.paid_at ?? ''}` : `Ожидается до ${payment.due_date}`}</small></div><strong>{rub(payment.amount)}</strong>{payment.status === 'pending' && <button className="outline" onClick={() => markPaid(payment)}>Получено</button>}</div>)}{payments.length === 0 && <p className="muted">Платежей пока нет</p>}</div></section>
    </main></div>;
}
function Brand() { return <div className="brand"><div className="brand-mark">п</div><span>практика</span></div>; }

