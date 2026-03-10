import { useState } from 'react';
import { ConversationDetail } from './components/ConversationDetail';
import { ConversationPanel } from './components/ConversationPanel';
import { KnowledgePanel } from './components/KnowledgePanel';
import { useConversations } from './hooks/useConversations';
import { apiClient } from './services/apiClient';

export function App() {
  const { items, selected, loading, error, refresh, openConversation } = useConversations();
  const [actionError, setActionError] = useState('');
  const [busy, setBusy] = useState(false);

  async function handleUpload(payload) {
    setBusy(true);
    setActionError('');
    try {
      return await apiClient.uploadKnowledge(payload);
    } catch (err) {
      setActionError(err.message || 'Failed to upload document');
      throw err;
    } finally {
      setBusy(false);
    }
  }



  return (
    <main className="container">
      <header className="hero">
        <h1>GenAI WhatsApp Admin</h1>
        <p>Operate knowledge ingestion, RAG indexing, and live conversation monitoring.</p>
      </header>

      {error ? <p className="error">{error}</p> : null}
      {actionError ? <p className="error">{actionError}</p> : null}

      <section className="grid">
        <KnowledgePanel onUpload={handleUpload} busy={busy} />
        <ConversationPanel
          conversations={items}
          loading={loading}
          onRefresh={refresh}
          onOpen={openConversation}
        />
      </section>

      <ConversationDetail conversation={selected} />
    </main>
  );
}
