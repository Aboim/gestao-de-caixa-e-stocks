import { useState, useEffect, useCallback } from 'react';
import { getProducts, createProduct, updateProduct, deleteProduct } from '../api';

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

export default function Products() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dialog, setDialog] = useState(null);
  const [form, setForm] = useState({ name: '', price: '', stock: '' });
  const [editingId, setEditingId] = useState(null);
  const [message, setMessage] = useState('');

  const fetchProducts = useCallback(async () => {
    try {
      const data = await getProducts();
      setProducts(Array.isArray(data) ? data : []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchProducts(); }, [fetchProducts]);

  const openNew = () => {
    setEditingId(null);
    setForm({ name: '', price: '', stock: '' });
    setDialog('form');
  };

  const openEdit = (p) => {
    setEditingId(p.id);
    setForm({ name: p.ProductName || '', price: String(p.unitPrice || ''), stock: String(p.Stock || '') });
    setDialog('form');
  };

  const handleSave = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await updateProduct(editingId, form);
      } else {
        await createProduct(form);
      }
      setDialog(null);
      setMessage(editingId ? 'Produto atualizado.' : 'Produto criado.');
      await fetchProducts();
    } catch (err) {
      setMessage(`Erro: ${err.message}`);
    }
  };

  const handleDelete = async (id) => {
    try {
      await deleteProduct(id);
      setMessage('Produto eliminado.');
      await fetchProducts();
    } catch (err) {
      setMessage(`Erro: ${err.message}`);
    }
  };

  if (loading) return <p style={{ color: MUTED }}>A carregar...</p>;
  if (error) return <p style={{ color: ERROR }}>Erro: {error}</p>;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ fontSize: 24, color: TITLE }}>Produtos</h2>
        <button onClick={openNew} style={{
          background: PRIMARY, color: '#fff', border: 'none',
          padding: '10px 20px', borderRadius: 8, fontSize: 14, fontWeight: 600,
          cursor: 'pointer',
        }}>
          + Adicionar produto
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
              <th style={thStyle}>Nome</th>
              <th style={thStyle}>Preco</th>
              <th style={thStyle}>Stock</th>
              <th style={thStyle}>Acoes</th>
            </tr>
          </thead>
          <tbody>
            {products.length === 0 ? (
              <tr>
                <td colSpan={5} style={{ ...tdStyle, textAlign: 'center', color: MUTED, padding: 40 }}>
                  Nenhum produto. Adicione o primeiro.
                </td>
              </tr>
            ) : (
              products.map((p) => (
                <tr key={p.id}>
                  <td style={tdStyle}>{p.id}</td>
                  <td style={tdStyle}>{p.ProductName}</td>
                  <td style={tdStyle}>{`\u20AC${(p.unitPrice ?? 0).toFixed(2)}`}</td>
                  <td style={{ ...tdStyle, color: (p.Stock ?? 0) < 5 ? '#F87171' : TITLE }}>
                    {p.Stock ?? 0}
                    {(p.Stock ?? 0) < 5 ? ' \u26A0' : ''}
                  </td>
                  <td style={tdStyle}>
                    <button onClick={() => openEdit(p)} style={{
                      background: 'none', border: 'none', color: PRIMARY, cursor: 'pointer', marginRight: 12, fontSize: 13,
                    }}>Editar</button>
                    <button onClick={() => handleDelete(p.id)} style={{
                      background: 'none', border: 'none', color: ERROR, cursor: 'pointer', fontSize: 13,
                    }}>Eliminar</button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {dialog === 'form' && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
        }} onClick={() => setDialog(null)}>
          <form onSubmit={handleSave} style={{
            background: CARD_BG, border: `1px solid ${CARD_BORDER}`,
            borderRadius: 12, padding: 28, width: 400,
          }} onClick={(e) => e.stopPropagation()}>
            <h3 style={{ fontSize: 18, color: TITLE, marginBottom: 20 }}>
              {editingId ? 'Editar produto' : 'Novo produto'}
            </h3>

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 4 }}>Nome</label>
            <input
              autoFocus
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 12,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 4 }}>Preco (€)</label>
            <input
              type="number"
              step="0.01"
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 12,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
              value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })}
            />

            <label style={{ display: 'block', fontSize: 13, color: MUTED, marginBottom: 4 }}>Stock</label>
            <input
              type="number"
              style={{
                width: '100%', padding: '8px 12px', borderRadius: 8, marginBottom: 8,
                background: INPUT_BG, border: `1px solid ${CARD_BORDER}`, color: TITLE,
                fontSize: 14, outline: 'none',
              }}
              value={form.stock}
              onChange={(e) => setForm({ ...form, stock: e.target.value })}
            />

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 12, marginTop: 20 }}>
              <button type="button" onClick={() => setDialog(null)} style={{
                background: 'transparent', border: `1px solid ${CARD_BORDER}`,
                color: TITLE, padding: '8px 20px', borderRadius: 8, cursor: 'pointer', fontSize: 13,
              }}>Cancelar</button>
              <button type="submit" style={{
                background: PRIMARY, color: '#fff', border: 'none',
                padding: '8px 20px', borderRadius: 8, cursor: 'pointer', fontSize: 13, fontWeight: 600,
              }}>Guardar</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
