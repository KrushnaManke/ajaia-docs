import { useEffect, useState } from 'react'
import { BrowserRouter, Navigate, Route, Routes, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { useEditor, EditorContent } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import Underline from '@tiptap/extension-underline'
import {
  ArrowLeft, Bold, Clock3, FileText, Italic, List, ListOrdered,
  LogOut, Plus, Search, Share2, Underline as UnderlineIcon, Upload, Users, X
} from 'lucide-react'
import './App.css'

const API = import.meta.env.VITE_API_URL
  || (typeof window !== 'undefined' && !['localhost', '127.0.0.1'].includes(window.location.hostname)
    ? window.location.origin
    : 'http://127.0.0.1:8001')

type User = { id: string; name: string; email: string }
type Document = {
  id: string; title: string; content: unknown; owner_id: string
  owner_name: string; permission: 'owner' | 'editor'; updated_at: string
}
type Share = { id: string; user_id: string; name: string; email: string; permission: 'editor' }

async function api(path: string, options: RequestInit = {}) {
  const token = localStorage.getItem('ajaia_token')
  const response = await fetch(`${API}${path}`, {
    ...options,
    credentials: 'include',
    headers: {
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(body.detail || 'Request failed')
  }
  if (response.status === 204) return null
  return response.json()
}

function Login() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('krishna@example.com')
  const [password, setPassword] = useState('password')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const data = await api('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
      localStorage.setItem('ajaia_token', data.token)
      navigate('/')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="login-page">
      <section className="login-brand">
        <div className="brand-mark"><FileText size={24} /></div>
        <strong>Ajaia Docs</strong>
      </section>
      <section className="login-card">
        <h1>Welcome back</h1>
        <p>Sign in to continue to your workspace.</p>
        <form onSubmit={submit}>
          <label>Email</label>
          <input value={email} onChange={e => setEmail(e.target.value)} type="email" required />
          <label>Password</label>
          <input value={password} onChange={e => setPassword(e.target.value)} type="password" required />
          {error && <div className="error">{error}</div>}
          <button className="primary full" disabled={loading}>{loading ? 'Signing in...' : 'Sign in'}</button>
        </form>
        <div className="demo-users">
          <span>Demo accounts</span>
          {['krishna@example.com', 'rahul@example.com', 'priya@example.com'].map(account => (
            <button key={account} onClick={() => setEmail(account)} type="button">{account}</button>
          ))}
        </div>
      </section>
    </main>
  )
}

function Shell({ user, children }: { user: User; children: React.ReactNode }) {
  const navigate = useNavigate()
  async function logout() {
    try { await api('/api/auth/logout', { method: 'POST' }) } catch {}
    localStorage.removeItem('ajaia_token')
    navigate('/login')
  }
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark"><FileText size={20} /></div><span>Ajaia Docs</span></div>
        <nav>
          <button className="nav-active" onClick={() => navigate('/')}><FileText size={18} />My documents</button>
          <button onClick={() => navigate('/?view=shared')}><Users size={18} />Shared with me</button>
        </nav>
        <div className="profile">
          <div className="avatar">{user.name.charAt(0)}</div>
          <div><strong>{user.name}</strong><small>{user.email}</small></div>
          <button aria-label="Log out" onClick={logout}><LogOut size={16} /></button>
        </div>
      </aside>
      {children}
    </div>
  )
}

function DocumentCard({ document, onOpen }: { document: Document; onOpen: () => void }) {
  const date = new Date(document.updated_at)
  return (
    <button className="document-card" onClick={onOpen}>
      <div className="doc-preview"><FileText size={42} strokeWidth={1.2} /></div>
      <div className="doc-info">
        <strong>{document.title}</strong>
        <small>{document.permission === 'owner' ? 'Owned by you' : `Shared by ${document.owner_name}`}</small>
        <span><Clock3 size={13} /> Edited {date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}</span>
      </div>
    </button>
  )
}

function Dashboard({ user }: { user: User }) {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const [documents, setDocuments] = useState<Document[]>([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function load() {
    setLoading(true)
    try { setDocuments(await api('/api/documents')) } catch (err) { setError(err instanceof Error ? err.message : 'Failed to load') }
    finally { setLoading(false) }
  }
  useEffect(() => { load() }, [])

  async function createDocument() {
    try {
      const doc = await api('/api/documents', { method: 'POST', body: JSON.stringify({ title: 'Untitled document', content: { type: 'doc', content: [{ type: 'paragraph' }] } }) })
      navigate(`/documents/${doc.id}`)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create document') }
  }

  async function upload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (!file) return
    const form = new FormData()
    form.append('file', file)
    setError('')
    setLoading(true)
    try {
      const data = await fetch(`${API}/api/documents/upload`, {
        method: 'POST',
        credentials: 'include',
        headers: { Authorization: `Bearer ${localStorage.getItem('ajaia_token')}` },
        body: form,
      }).then(async response => {
        const body = await response.json()
        if (!response.ok) throw new Error(body.detail || 'Upload failed')
        return body
      })
      navigate(`/documents/${data.id}`)
    } catch (err) { setError(err instanceof Error ? err.message : 'Upload failed') }
    finally { setLoading(false); event.target.value = '' }
  }

  const shared = searchParams.get('view') === 'shared'
  const filtered = documents.filter(doc =>
    (shared ? doc.permission === 'editor' : doc.permission === 'owner') &&
    doc.title.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <Shell user={user}>
      <main className="dashboard">
        <header className="topbar">
          <div className="search"><Search size={18} /><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search documents" /></div>
          <button className="icon-button" onClick={() => navigate(0)}><Upload size={18} /></button>
        </header>
        <section className="content">
          <div className="page-heading">
            <div><h1>{shared ? 'Shared with me' : 'My documents'}</h1><p>{shared ? 'Documents others have shared with you' : 'Create, edit, and organize your work'}</p></div>
            <div className="actions">
              <label className="secondary upload-button"><Upload size={17} />Upload file<input type="file" accept=".txt,.md,text/plain,text/markdown" onChange={upload} /></label>
              <button className="primary" onClick={createDocument}><Plus size={17} />New document</button>
            </div>
          </div>
          {error && <div className="error-banner">{error}<button onClick={() => setError('')}><X size={14} /></button></div>}
          {loading ? <div className="loading">Loading documents...</div> : filtered.length ? (
            <div className="document-grid">
              {filtered.map(doc => <DocumentCard key={doc.id} document={doc} onOpen={() => navigate(`/documents/${doc.id}`)} />)}
            </div>
          ) : (
            <div className="empty"><div><FileText size={32} /></div><h2>{shared ? 'No shared documents' : 'Create your first document'}</h2><p>{shared ? 'Shared documents will appear here.' : 'Start with a blank document or import a TXT or Markdown file.'}</p>{!shared && <button className="primary" onClick={createDocument}><Plus size={17} />New document</button>}</div>
          )}
        </section>
      </main>
    </Shell>
  )
}

function ShareDialog({ documentId, onClose }: { documentId: string; onClose: () => void }) {
  const [email, setEmail] = useState('')
  const [shares, setShares] = useState<Share[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  async function load() { try { setShares(await api(`/api/documents/${documentId}/shares`)) } catch (err) { setError(err instanceof Error ? err.message : 'Could not load collaborators') } }
  useEffect(() => { load() }, [documentId])
  async function share(event: React.FormEvent) {
    event.preventDefault(); setLoading(true); setError('')
    try { await api(`/api/documents/${documentId}/share`, { method: 'POST', body: JSON.stringify({ email, permission: 'editor' }) }); setEmail(''); await load() }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not share') }
    finally { setLoading(false) }
  }
  async function revoke(userId: string) {
    try { await api(`/api/documents/${documentId}/share/${userId}`, { method: 'DELETE' }); await load() }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not revoke access') }
  }
  return (
    <div className="modal-backdrop" onMouseDown={e => e.target === e.currentTarget && onClose()}>
      <section className="share-dialog">
        <div className="dialog-heading"><div><h2>Share document</h2><p>Add people as editors</p></div><button onClick={onClose}><X size={18} /></button></div>
        <form onSubmit={share} className="share-form">
          <input value={email} onChange={e => setEmail(e.target.value)} type="email" placeholder="Enter email address" required />
          <select defaultValue="editor"><option value="editor">Editor</option></select>
          <button className="primary" disabled={loading}>{loading ? 'Sharing...' : 'Share'}</button>
        </form>
        {error && <div className="error">{error}</div>}
        <div className="collaborators">
          <span>People with access</span>
          {shares.length ? shares.map(share => (
            <div className="collaborator" key={share.id}><div className="avatar">{share.name.charAt(0)}</div><div><strong>{share.name}</strong><small>{share.email}</small></div><span>Editor</span><button onClick={() => revoke(share.user_id)}><X size={15} /></button></div>
          )) : <p className="muted">No collaborators yet.</p>}
        </div>
      </section>
    </div>
  )
}

function DocumentPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [document, setDocument] = useState<Document | null>(null)
  const [title, setTitle] = useState('')
  const [status, setStatus] = useState<'Saved' | 'Saving...' | 'Save failed'>('Saved')
  const [error, setError] = useState('')
  const [shareOpen, setShareOpen] = useState(false)
  const saveTimer = useState<ReturnType<typeof setTimeout> | null>(null)
  const sequence = useState(0)

  const editor = useEditor({
    extensions: [StarterKit, Underline],
    content: { type: 'doc', content: [{ type: 'paragraph' }] },
    editable: true,
    onUpdate: ({ editor }) => queueSave(editor.getJSON()),
  })

  useEffect(() => {
    api(`/api/documents/${id}`).then(doc => {
      setDocument(doc); setTitle(doc.title)
      editor?.commands.setContent(doc.content, { emitUpdate: false })
      editor?.setEditable(doc.permission === 'owner' || doc.permission === 'editor', false)
    }).catch(err => setError(err instanceof Error ? err.message : 'Could not open document'))
  }, [id])

  async function saveContent(nextTitle: string, content: unknown) {
    const requestId = ++sequence[0]
    setStatus('Saving...')
    try {
      const saved = await api(`/api/documents/${id}`, { method: 'PATCH', body: JSON.stringify({ title: nextTitle, content }) })
      if (requestId === sequence[0]) setStatus('Saved')
      setDocument(saved)
    } catch (err) {
      if (requestId === sequence[0]) setStatus('Save failed')
      setError(err instanceof Error ? err.message : 'Failed to save')
    }
  }

  function queueSave(content: unknown) {
    if (saveTimer[0]) clearTimeout(saveTimer[0])
    setStatus('Saving...')
    const timer = setTimeout(() => saveContent(title, content), 800)
    saveTimer[1](timer)
  }

  function titleChanged(value: string) {
    setTitle(value)
    if (saveTimer[0]) clearTimeout(saveTimer[0])
    setStatus('Saving...')
    const timer = setTimeout(() => saveContent(value, editor?.getJSON()), 800)
    saveTimer[1](timer)
  }

  async function retrySave() { await saveContent(title, editor?.getJSON()) }
  async function deleteDocument() {
    if (!confirm('Delete this document?')) return
    try { await api(`/api/documents/${id}`, { method: 'DELETE' }); navigate('/') } catch (err) { setError(err instanceof Error ? err.message : 'Could not delete') }
  }

  if (error && !document) return <main className="error-page"><h1>Unable to open document</h1><p>{error}</p><button className="primary" onClick={() => navigate('/')}>Back to documents</button></main>

  return (
    <main className="editor-page">
      <header className="editor-header">
        <button className="icon-button" onClick={() => navigate('/')}><ArrowLeft size={19} /></button>
        <input className="title-input" value={title} onChange={e => titleChanged(e.target.value)} disabled={document?.permission !== 'owner'} aria-label="Document title" />
        <div className={`save-status ${status === 'Save failed' ? 'failed' : ''}`}>
          {status === 'Save failed' ? <><span>Save failed</span><button onClick={retrySave}>Retry</button></> : status}
        </div>
        {document?.permission === 'owner' && <button className="secondary" onClick={() => setShareOpen(true)}><Share2 size={16} />Share</button>}
        {document?.permission === 'owner' && <button className="icon-button delete" onClick={deleteDocument}><X size={17} /></button>}
      </header>
      {error && <div className="editor-error">{error}</div>}
      <div className="toolbar">
        <button onClick={() => editor?.chain().focus().toggleHeading({ level: 1 }).run()} title="Heading"><span className="heading-icon">H1</span></button>
        <button onClick={() => editor?.chain().focus().toggleBold().run()} className={editor?.isActive('bold') ? 'active' : ''} title="Bold"><Bold size={17} /></button>
        <button onClick={() => editor?.chain().focus().toggleItalic().run()} className={editor?.isActive('italic') ? 'active' : ''} title="Italic"><Italic size={17} /></button>
        <button onClick={() => editor?.chain().focus().toggleUnderline().run()} className={editor?.isActive('underline') ? 'active' : ''} title="Underline"><UnderlineIcon size={17} /></button>
        <div className="divider" />
        <button onClick={() => editor?.chain().focus().toggleBulletList().run()} className={editor?.isActive('bulletList') ? 'active' : ''} title="Bulleted list"><List size={17} /></button>
        <button onClick={() => editor?.chain().focus().toggleOrderedList().run()} className={editor?.isActive('orderedList') ? 'active' : ''} title="Numbered list"><ListOrdered size={17} /></button>
      </div>
      <div className="paper"><EditorContent editor={editor} /></div>
      {shareOpen && <ShareDialog documentId={id!} onClose={() => setShareOpen(false)} />}
    </main>
  )
}

function ProtectedApp() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    api('/api/auth/me').then(setUser).catch(() => setUser(null)).finally(() => setLoading(false))
  }, [])
  if (loading) return <main className="loading-screen">Loading...</main>
  if (!user) return <Navigate to="/login" replace />
  return (
    <Routes>
      <Route path="/" element={<Dashboard user={user} />} />
      <Route path="/documents/:id" element={<DocumentPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return <BrowserRouter><Routes><Route path="/login" element={<Login />} /><Route path="/*" element={<ProtectedApp />} /></Routes></BrowserRouter>
}
