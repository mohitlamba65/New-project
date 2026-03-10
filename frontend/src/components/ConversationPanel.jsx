export function ConversationPanel({ conversations, loading, onRefresh, onOpen }) {
  return (
    <section className="card">
      <h2>Conversations</h2>
      <button type="button" onClick={onRefresh} disabled={loading}>
        {loading ? 'Refreshing...' : 'Refresh'}
      </button>

      <ul className="list">
        {conversations.map((conversation) => (
          <li key={conversation.id} className="listItem">
            <div>
              <strong>{conversation.user_phone}</strong>
              <p>{conversation.status}</p>
            </div>
            <button type="button" onClick={() => onOpen(conversation.id)}>
              Open #{conversation.id}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
