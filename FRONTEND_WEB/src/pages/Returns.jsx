import { useState, useEffect, useCallback } from 'react';
import { getReturns, getSales, getProducts, createReturn } from '../api';

const CARD_BG = '#1E293B';
const CARD_BORDER = '#334155';
const PRIMARY = '#14B8A6';
const ERROR = '#EF4444';
const MUTED = '#94A3B8';
const TITLE = '#F1F5F9';
const INPUT_BG = '#0F172A';

const thStyle = {
  textAlign: 'left', padding: '10px 12px', fontSize: 13,
  fontWeight: 600, color: MUTED, borderBottom: `1px solid ${CARD_BORDER}`,
};
const tdStyle = {
  padding: '10px 12px', fontSize: 13, color: TITLE,
  borderBottom: `1px solid ${CARD_BORDER}`,
};

function groupSalesByTransaction(sales) {
  const groups = {};
  for (const s of sales) {
    if ((s.Quantity ?? 0) <= 0) continue;
    const key = s.TransactionId ? `t-${s.TransactionId}` : `legacy-${s.id}`;
    if (!groups[key]) groups[key] = [];
    groups[key].push(s);
  }
  return groups;
}

export default function Returns() {
  const [returns, setReturns] = useState([]);
  const [sales, setSales] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dialog, setDialog] = useState(false);
  const [selectedTransaction, setSelectedTransaction] = useState('');
  const [reason, setReason] = useState('');
  const [returnQuantities, setReturnQuantities] = useState({});
  const [message, setMessage] = useState('');

  const productNames = Object.fromEntries(
    products.map((p) => [p.id, p.ProductName || `#${p.id}`])
  );
  const transactions = groupSalesByTransaction(sales);

  const fetchData = useCallback(async () => {
    try {
      const [r, s, p] = await Promise.all([getReturns(), getSales(), getProducts()]);
      setReturns(Array.isArray(r) ? r : []);
      setSales(Array.isArray(s) ? s : []);
      setProducts(Array.isArray(p) ? p : []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const openDialog = () => {
    setReturnQuantities({});
    setReason('');
    const keys = Object.keys(transactions);
    setSelectedTransaction(keys.length > 0 ? keys[0] : '');
    setDialog(true);
  };

  const handleTransactionSelect = (key) => {
    setSelectedTransaction(key);
    setReturnQuantities({});
  };

  const handleCreateReturn = async (e) => {
    e.preventDefault();
    if (!reason.trim()) {
      setMessage('Indique o motivo da devolucao.');
      return;
    }
    const lines = transactions[selectedTransaction] || [];
    const toReturn = [];
    for (const line of lines) {
      const qty = parseInt(returnQuantities[line.id] || '0', 10);
      if (qty > 0) {
        if (qty > (line.Quantity ?? 0)) {
          setMessage(`Quantidade a devolver nao pode exceder ${line.Quantity}.`);
          return;
        }
        toReturn.push({ line, qty });
      }
    }
    if (toReturn.length === 0) {
      setMessage('Indique a quantidade a devolver em pelo menos um item.');
      return;
    }
    try {
      for (const { line, qty } of toReturn) {
        await createReturn({
          sale_id: line.id,
          product_id: line.ProductItem,
          quantity: qty,
          reason: reason.trim(),
        });
      }
      setDialog(false);
      setMessage('Devolucao registada.');
      await fetchData();
    } catch (err) {
      setMessage(`Erro: ${err.message}`);
    }
  };

  if (loading) return <p style={{ color: MUTED }}>A carregar...</p>;
  if (error) return <p style={{ color: ERROR }}>Erro: {error}</p>;

  const selectedLines = transactions[selectedTransaction] || [];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ fontSize: 24, color: TITLE }}>Devolucoes</h2>
        <button onClick={openDialog} style={{
          background: PRIMARY, color: '#fff', border: 'none',
          padding: '10px 20px', borderRadius: 8, fontSize: 14, fontWeight: 600,
          cursor: 'pointer',
        }}>
          + Nova devolucao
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

      <div style={{
        background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
        borderRadius: 12, overflow: 'hidden',
      }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr>
              <th style={thStyle}>ID</th>
              <th style={thStyle}>Venda</th>
              <th style={thStyle}>Produto</th>
              <th style={thStyle}>Qtd</th>
              <th style={thStyle}>Motivo</th>
            </tr>
          </thead>
          <tbody>
            {returns.length === 0 ? (
              <tr>
                <td colSpan={5} style={{ ...tdStyle, textAlign: 'center', color: MUTED, padding: 40 }}>
                  Nenhuma devolucao. Registe a primeira.
                </td>
              </tr>
            ) : (
              returns.map((r) => (
                <tr key={r.id}>
                  <td style={tdStyle}>{r.id}</td>
                  <td style={tdStyle}>{r.SaleId ?? '-'}</td>
                  <td style={tdStyle}>{productNames[r.ProductItem] || `#${r.ProductItem}`}</td>
                  <td style={tdStyle}>{r.Quantity}</td>
                  <td style={tdStyle}>{r.Reason || ''}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {dialog && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
        }} onClick={() => setDialog(false)}>
          <form onSubmit={handleCreateReturn} style={{
            background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
            borderRadius: 12, padding: 28, width: 500, maxHeight: '80vh', overflow: 'auto',
          }} onClick={(e) => e.stopPropagation()}>
            <h3 style={{ fontSize: 18, color: TITLE, marginBottom: 20 }}>Nova devolucao</h3>

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 4 }}>Venda</label>
            <select
              value={selectedTransaction}
              onChange={(e) => handleTransactionSelect(e.target.value)}
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 16,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
            >
              {Object.entries(transactions).map(([key, lines]) => {
                const rawTid = key.startsWith('t-') ? key.slice(2) : key;
                const label = key.startsWith('legacy-')
                  ? `Venda linha ${lines[0].id}`
                  : `Venda #${rawTid} (${lines.length} artigo${lines.length !== 1 ? 's' : ''})`;
                return <option key={key} value={key}>{label}</option>;
              })}
            </select>

            {selectedLines.length > 0 && (
              <>
                <p style={{ fontSize: 13, color: MUTED, marginBottom: 8 }}>
                  Itens da venda - indique a quantidade a devolver:
                </p>
                {selectedLines.map((line) => (
                  <div key={line.id} style={{
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    padding: '8px 0', borderBottom: `1px solid ${CARD_BORDER}`, marginBottom: 4,
                  }}>
                    <span style={{ color: TITLE, fontSize: 13, flex: 1 }}>
                      {productNames[line.ProductItem] || `#${line.ProductItem}`}
                    </span>
                    <span style={{ color: MUTED, fontSize: 12, marginRight: 12 }}>
                      Vendidos: {line.Quantity}
                    </span>
                    <input
                      type="number"
                      min="0"
                      max={line.Quantity ?? 0}
                      placeholder="0"
                      style={{
                        width: 70, padding: '6px 8px', borderRadius: 6,
                        background: INPUT_BG, border: `1px solid ${CARD_BORDER}`,
                        color: TITLE, fontSize: 13, outline: 'none', textAlign: 'center',
                      }}
                      value={returnQuantities[line.id] || ''}
                      onChange={(e) =>
                        setReturnQuantities({ ...returnQuantities, [line.id]: e.target.value })
                      }
                    />
                  </div>
                ))}
              </>
            )}

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginTop: 16, marginBottom: 4 }}>
              Motivo (obrigatorio)
            </label>
            <input
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 8,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
              value={reason}
              onChange={(e) => setReason(e.target.value)}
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
