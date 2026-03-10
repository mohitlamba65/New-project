import { useState } from 'react';

export function KnowledgePanel({ onUpload, busy }) {
  const [title, setTitle] = useState('');
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState('');

  async function handleUpload(event) {
    event.preventDefault();
    if (!file) {
      setStatus('Please select a file.');
      return;
    }
    setStatus('Processing & indexing documentation...');

    const formData = new FormData();
    formData.append('title', title);
    formData.append('file', file);

    try {
      const data = await onUpload(formData);
      setStatus(`Successfully indexed ${data.chunks} chunks from "${title}" (Doc #${data.doc_id})`);
      setTitle('');
      setFile(null);
      event.target.reset(); // clear the file input visually
    } catch (err) {
      setStatus('');
      // Error is also handled by App.jsx
    }
  }

  return (
    <section className="card">
      <h2>Knowledge Operations</h2>
      <form onSubmit={handleUpload}>
        <label htmlFor="title">Document title</label>
        <input id="title" value={title} onChange={(e) => setTitle(e.target.value)} required />

        <label htmlFor="file">Upload Documentation Text File (.txt, .md)</label>
        <input id="file" type="file" accept=".txt,.md,.csv" onChange={(e) => setFile(e.target.files[0])} required />

        <button type="submit" disabled={busy}>
          {busy ? 'Uploading & Indexing...' : 'Upload & Index Document'}
        </button>
      </form>

      {status ? <p className="status">{status}</p> : null}
    </section>
  );
}
