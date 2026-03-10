export function ConversationDetail({ conversation }) {
  if (!conversation) {
    return null;
  }

  return (
    <section className="card detail">
      <h2>Conversation #{conversation.id}</h2>
      <p>{conversation.user_phone}</p>
      <ul className="list">
        {conversation.messages.map((message, index) => (
          <li key={`${message.created_at}-${index}`} className="messageItem">
            <strong>{message.role}:</strong> {message.body}
          </li>
        ))}
      </ul>
    </section>
  );
}
