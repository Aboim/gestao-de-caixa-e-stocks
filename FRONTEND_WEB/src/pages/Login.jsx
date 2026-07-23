import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login, isAuthenticated } from '../api';

const CARD_BG = '#1E293B';
const CARD_BORDER = '#334155';
const PRIMARY = '#14B8A6';
const ERROR = '#EF4444';
const MUTED = '#94A3B8';
const TITLE = '#F1F5F9';
const INPUT_BG = '#0F172A';

export default function Login() {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  if (isAuthenticated()) {
    navigate('/dashboard', { replace: true });
    return null;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!username.trim() || !password) {
      setError('Preencha utilizador e palavra-passe.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      await login(username.trim(), password);
      navigate('/dashboard');
    } catch {
      setError('Utilizador ou palavra-passe incorretos.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      minHeight: '100vh', background: '#0F172A', padding: 32,
    }}>
      <form onSubmit={handleSubmit} style={{
        width: 380, background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
        borderRadius: 12, padding: 36,
      }}>
        <h2 style={{ fontSize: 22, color: TITLE, marginBottom: 4 }}>Administracao</h2>
        <p style={{ fontSize: 14, color: MUTED, marginBottom: 24 }}>Inicie sessao para continuar</p>

        <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 6 }}>Utilizador</label>
        <input
          autoFocus
          style={{
            width: '100%', padding: '10px 12px', borderRadius: 8,
            background: INPUT_BG, border: `1px solid ${CARD_BORDER}`,
            color: TITLE, fontSize: 14, marginBottom: 16, outline: 'none',
          }}
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 6 }}>Palavra-passe</label>
        <input
          type="password"
          style={{
            width: '100%', padding: '10px 12px', borderRadius: 8,
            background: INPUT_BG, border: `1px solid ${CARD_BORDER}`,
            color: TITLE, fontSize: 14, marginBottom: 12, outline: 'none',
          }}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        {error && (
          <p style={{ fontSize: 13, color: ERROR, marginBottom: 12 }}>{error}</p>
        )}

        <button
          type="submit"
          disabled={loading}
          style={{
            width: '100%', padding: '10px', borderRadius: 8,
            background: loading ? '#0D9488' : PRIMARY,
            color: '#fff', border: 'none', fontSize: 14, fontWeight: 600,
            cursor: loading ? 'default' : 'pointer',
            marginTop: 8,
          }}
        >
          {loading ? 'A entrar...' : 'Entrar'}
        </button>
      </form>
    </div>
  );
}
