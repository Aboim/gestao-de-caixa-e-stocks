import { useState, useEffect, useCallback } from 'react';
import { getSales, getProducts, createSale } from '../api';

const CARD_BG = '#1E293B';
const CARD_BORDER = '#334155';
const PRIMARY = '#14B8A6';
const ERROR = '#EF4444';
const MUTED = '#94A3B8';
const TITLE = '#F1F5F9';
const INPUT_BG = '#0F172A';

function groupByTransaction(sales) {
  const groups = {};
  for (const s of sales) {
    if ((s.Quantity ?? 0) <= 0) continue;
    const tid = s.TransactionId != null ? s.TransactionId : `legacy-${s.id}`;
    if (!groups[tid]) groups[tid] = [];
    groups[tid].push(s);
  }
  return Object.keys(groups)
    .sort((a, b) => {
      const maxA = Math.max(...groups[a].map((x) => x.id ?? 0));
      const maxB = Math.max(...groups[b].map((x) => x.id ?? 0));
      return maxB - maxA;
    })
    .map((k) => groups[k]);
}

export default function Sales() {
  const [sales, setSales] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dialog, setDialog] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState('');
  const [quantity, setQuantity] = useState('1');
  const [message, setMessage] = useState('');

  const productNames = Object.fromEntries(
    products.map((p) => [p.id, p.ProductName || `#${p.id}`])
  );

  const fetchData = useCallback(async () => {
    try {
      const [s, p] = await Promise.all([getSales(), getProducts()]);
      setSales(Array.isArray(s) ? s : []);
      setProducts(Array.isArray(p) ? p : []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const handleCreateSale = async (e) => {
    e.preventDefault();
    if (!selectedProduct) return;
    try {
      await createSale([{ product_id: selectedProduct, quantity: parseInt(quantity, 10) || 1 }]);
      setDialog(false);
      setMessage('Venda registada.');
      await fetchData();
    } catch (err) {
      setMessage(`Erro: ${err.message}`);
    }
  };

  if (loading) return <p style={{ color: MUTED }}>A carregar...</p>;
  if (error) return <p style={{ color: ERROR }}>Erro: {error}</p>;

  const groups = groupByTransaction(sales);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ fontSize: 24, color: TITLE }}>Vendas</h2>
        <button onClick={() => setDialog(true)} style={{
          background: PRIMARY, color: '#fff', border: 'none',
          padding: '10px 20px', borderRadius: 8, fontSize: 14, fontWeight: 600,
          cursor: 'pointer',
        }}>
          + Nova venda
        </button>
      </div>

      {message && (
        <div style={{
          padding: '10px 16px', borderRadius: 8, marginBottom: 16,
          background: message.startsWith('Erro') ? '#7F1D1D' : '#064E3B',
          color: '#fff', fontSize: 13,
        }}>
          {message}
          <button onClick={() => setMessage('')} style={{
            marginLeft: 16, background: 'none', border: 'none', color: '#fff', cursor: 'pointer',
          }}>x</button>
        </div>
      )}

      {groups.length === 0 ? (
        <div style={{
          background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
          borderRadius: 12, padding: 40, textAlign: 'center', color: MUTED,
        }}>
          Nenhuma venda. Registe a primeira.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {groups.map((lines) => {
            const tid = lines[0].TransactionId;
            const label = tid != null ? `Venda #${tid}` : `Venda linha ${lines[0].id}`;
            const total = lines.reduce((sum, s) => sum + (s.Saletotal ?? 0), 0);
            return (
              <div key={tid ?? lines[0].id} style={{
                background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
                borderRadius: 12, padding: 16,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                  <span style={{ fontWeight: 600, color: TITLE }}>{label}</span>
                  <span style={{ fontWeight: 700, color: PRIMARY }}>{`Total: \u20AC${total.toFixed(2)}`}</span>
                </div>
                <div style={{ borderTop: `1px solid ${CARD_BORDER}`, paddingTop: 12 }}>
                  {lines.map((s) => (
                    <div key={s.id} style={{
                      display: 'flex', justifyContent: 'space-between',
                      padding: '4px 0', fontSize: 13,
                    }}>
                      <span style={{ color: TITLE }}>{productNames[s.ProductItem] || `#${s.ProductItem}`}</span>
                      <span style={{ color: MUTED }}>{`x${s.Quantity} \u20AC${(s.Saletotal ?? 0).toFixed(2)}`}</span>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {dialog && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
        }} onClick={() => setDialog(false)}>
          <form onSubmit={handleCreateSale} style={{
            background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
            borderRadius: 12, padding: 28, width: 400,
          }} onClick={(e) => e.stopPropagation()}>
            <h3 style={{ fontSize: 18, color: TITLE, marginBottom: 20 }}>Nova venda</h3>

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 4 }}>Produto</label>
            <select
              value={selectedProduct}
              onChange={(e) => setSelectedProduct(e.target.value)}
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 12,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
            >
              <option value="">Selecione...</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>{p.ProductName}</option>
              ))}
            </select>

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 4 }}>Quantidade</label>
            <input
              type="number"
              min="1"
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 8,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
              value={quantity}
              onChange={(e) => setQuantity(e.target.value)}
            />

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 12, marginTop: 20 }}>
              <button type="button" onClick={() => setDialog(false)} style={{
                background: 'transparent', border: `1px solid ${CARD_BORDER}`,
                color: TITLE, padding: '8px 20px', borderRadius: 8, cursor: 'pointer', fontSize: 13,
              }}>Cancelar</button>
              <button type="submit" style={{
                background: PRIMARY, color: '#fff', border: 'none',
                padding: '8px 20px', borderRadius: 8, cursor: 'pointer', fontSize: 13, fontWeight: 600,
              }}>Registar</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
