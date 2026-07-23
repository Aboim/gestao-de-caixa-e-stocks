import { NavLink, useNavigate } from 'react-router-dom';
import { logout } from '../api';

const SIDEBAR_BG = '#1E293B';
const SIDEBAR_BORDER = '#334155';
const ACTIVE_BG = '#0F172A';
const HOVER_BG = '#334155';
const PRIMARY = '#14B8A6';
const MUTED = '#94A3B8';
const TITLE = '#F1F5F9';

const NAV_ITEMS = [
  { path: '/dashboard', label: 'Dashboard', icon: '📊' },
  { path: '/products', label: 'Produtos', icon: '📦' },
  { path: '/sales', label: 'Vendas', icon: '🛒' },
  { path: '/returns', label: 'Devolucoes', icon: '↩️' },
];

const styles = {
  sidebar: {
    width: 260,
    background: SIDEBAR_BG,
    borderRight: `1px solid ${SIDEBAR_BORDER}`,
    display: 'flex',
    flexDirection: 'column',
    padding: '24px 16px 20px',
    minHeight: '100vh',
    flexShrink: 0,
  },
  logoRow: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
    marginBottom: 32,
  },
  logoIcon: {
    width: 44,
    height: 44,
    borderRadius: 12,
    background: ACTIVE_BG,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: 20,
  },
  logoText: {
    fontSize: 16,
    fontWeight: 700,
    color: TITLE,
    lineHeight: 1.3,
  },
  logoSub: { fontSize: 11, color: MUTED, fontWeight: 400 },
  navList: { display: 'flex', flexDirection: 'column', gap: 4, flex: 1 },
  linkBase: {
    display: 'flex',
    alignItems: 'center',
    gap: 12,
    padding: '12px 16px',
    borderRadius: 12,
    textDecoration: 'none',
    fontSize: 14,
    fontWeight: 500,
    color: MUTED,
    transition: 'background 0.15s',
  },
  linkActive: {
    background: ACTIVE_BG,
    color: PRIMARY,
    fontWeight: 600,
  },
  footer: {
    borderTop: `1px solid ${SIDEBAR_BORDER}`,
    paddingTop: 16,
  },
  logoutBtn: {
    width: '100%',
    padding: '10px 16px',
    borderRadius: 12,
    border: 'none',
    background: 'transparent',
    color: MUTED,
    fontSize: 13,
    cursor: 'pointer',
    textAlign: 'left',
    display: 'flex',
    alignItems: 'center',
    gap: 8,
  },
  main: {
    flex: 1,
    padding: 32,
    overflow: 'auto',
    minHeight: '100vh',
  },
};

export default function Layout({ children }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      <aside style={styles.sidebar}>
        <div style={styles.logoRow}>
          <div style={styles.logoIcon}>🏪</div>
          <div>
            <div style={styles.logoText}>Gestao Caixa</div>
            <div style={styles.logoSub}>Stocks e Vendas</div>
          </div>
        </div>

        <nav style={styles.navList}>
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              style={({ isActive }) => ({
                ...styles.linkBase,
                ...(isActive ? styles.linkActive : {}),
              })}
              onMouseEnter={(e) => {
                if (!window.location.pathname.startsWith(item.path)) {
                  e.target.style.background = HOVER_BG;
                }
              }}
              onMouseLeave={(e) => {
                if (!window.location.pathname.startsWith(item.path)) {
                  e.target.style.background = 'transparent';
                }
              }}
            >
              <span>{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div style={styles.footer}>
          <button style={styles.logoutBtn} onClick={handleLogout}>
            🚪 Terminar sessao
          </button>
        </div>
      </aside>

      <main style={styles.main}>{children}</main>
    </div>
  );
}
