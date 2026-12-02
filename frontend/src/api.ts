export type Profile = { role: 'psychologist' | 'tutor'; timezone: string };
export type User = { id: number; username: string; profile: Profile };
export type Client = { id: number; full_name: string; email: string; phone: string; created_at: string };
export type Session = { id: number; client: number; client_name: string; starts_at: string; duration_minutes: number; title: string; fee: string; status: string };
export type Payment = { id: number; client: number; client_name: string; session: number | null; amount: string; status: 'pending' | 'paid'; due_date: string; paid_at: string | null };

function csrfToken() {
  return document.cookie.split('; ').find((part) => part.startsWith('csrftoken='))?.split('=')[1] ?? '';
}
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(path, {
    ...init,
    credentials: 'include',
    headers: {
      ...(init.body ? { 'Content-Type': 'application/json' } : {}),
      ...(init.method && !['GET', 'HEAD', 'OPTIONS'].includes(init.method.toUpperCase()) ? { 'X-CSRFToken': csrfToken() } : {}),
      ...init.headers,
    },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const details = Object.entries(body).map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(', ') : String(messages)}`).join('; ');
    throw new Error(body.detail || body.error || details || `Ошибка запроса (${response.status})`);
  }
  return response.status === 204 ? undefined as T : response.json();
}
export async function ensureCsrf() { await api('/api/auth/csrf/'); }
