import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'

type Message = {
  role: 'user' | 'assistant'
  content: string
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [draft, setDraft] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const content = draft.trim()
    if (!content || isSending) return

    const userMessage: Message = { role: 'user', content }
    const nextMessages = [...messages, userMessage]

    setIsSending(true)
    setError('')

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: nextMessages }),
      })

      if (!response.ok) {
        throw new Error(`The server returned HTTP ${response.status}.`)
      }

      const data = await response.json()
      if (typeof data?.reply !== 'string') {
        throw new Error('The server response is missing a reply.')
      }

      setMessages([...nextMessages, { role: 'assistant', content: data.reply }])
      setDraft('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not send the message.')
    } finally {
      setIsSending(false)
    }
  }

  return (
    <main className="sheet reading-page">
      <p className="folio">Development notebook / Chat</p>
      <h1>Chat <i>transcript.</i></h1>
      <p className="lede">Try the connection to the project’s Python backend. It echoes the latest message you send.</p>
      <section className="transcript" aria-label="Chat">
        <h2>Conversation</h2>
        <div role="log" aria-label="Conversation">
          {messages.length === 0 ? (
            <p className="empty-log">No messages yet.</p>
          ) : (
            <ol>
              {messages.map((message, index) => (
                <li key={index}>
                  <strong>{message.role === 'user' ? 'You' : 'Python'}</strong>
                  <p>{message.content}</p>
                </li>
              ))}
            </ol>
          )}
        </div>
        <form onSubmit={handleSubmit}>
          <label htmlFor="message">Your message</label>
          <Textarea id="message" rows={3} value={draft} onChange={(event) => setDraft(event.target.value)} readOnly={isSending} />
          {error && <p role="alert" className="error">{error} Your draft is here to retry.</p>}
          <Button size="lg" type="submit" disabled={isSending || !draft.trim()}>{isSending ? 'Sending…' : 'Send message →'}</Button>
        </form>
      </section>
    </main>
  )
}
