import { useState, useEffect } from 'react';
import { getDashboardSummary } from '../api';

const CARD_BG = '#1E293B';
const CARD_BORDER = '#334155';
const PRIMARY = '#14B8A6';
const MUTED = '#94A3B8';
const TITLE = '#F1F5F9';

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getDashboardSummary()
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <p style={{ color: '#EF4444' }}>Erro: {error}</p>;
  if (!data) return <p style={{ color: MUTED }}>A carregar...</p>;

  const cards = [
    { label: 'Produtos', value: data.total_products, color: '#2DD4BF' },
    { label: 'Valor em Stock', value: `\u20AC${data.total_stock_value?.toFixed(2)}`, color: '#2DD4BF' },
    { label: 'Vendas', value: data.total_sales_count, color: '#FBBF24' },
    { label: 'Receita', value: `\u20AC${data.total_revenue?.toFixed(2)}`, color: '#34D399' },
    { label: 'Devolucoes', value: data.total_returns_count, color: '#F87171' },
    { label: 'Stock Baixo', value: data.low_stock_products, color: data.low_stock_products > 0 ? '#F87171' : '#34D399' },
  ];

  return (
    <div>
      <h2 style={{ fontSize: 24, color: TITLE, marginBottom: 24 }}>Dashboard</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 20 }}>
        {cards.map((c) => (
          <div key={c.label} style={{
            background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
            borderRadius: 12, padding: 20,
          }}>
            <div style={{ fontSize: 22, fontWeight: 700, color: c.color, marginBottom: 4 }}>
              {c.value}
            </div>
            <div style={{ fontSize: 13, color: MUTED }}>{c.label}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
