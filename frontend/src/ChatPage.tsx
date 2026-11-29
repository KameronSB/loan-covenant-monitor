import { useState, type FormEvent } from 'react'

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
    <main className="flex-1 bg-slate-50 px-4 py-8 text-left text-slate-900 scheme-light sm:px-8 sm:py-12">
      <div className="mx-auto max-w-3xl">
        <h1 className="m-0 mb-6 text-3xl font-semibold tracking-tight text-slate-950 sm:text-4xl">
          AI chat
        </h1>

        <section aria-label="Chat" className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div role="log" aria-label="Conversation" className="p-4 sm:p-6">
            {messages.length === 0 ? (
              <p className="grid min-h-40 place-items-center text-center text-sm text-slate-600">
                Send your first message to start the conversation.
              </p>
            ) : (
              <ol className="flex flex-col gap-5">
                {messages.map((message, index) => {
                  const isUser = message.role === 'user'
                  return (
                    <li
                      key={index}
                      className={`max-w-[88%] rounded-2xl px-4 py-3 ${
                        isUser
                          ? 'self-end rounded-br-sm bg-indigo-700 text-white'
                          : 'self-start rounded-bl-sm bg-slate-100 text-slate-900'
                      }`}
                    >
                      <strong className="block text-xs font-semibold">{isUser ? 'You' : 'Assistant'}</strong>
                      <p className="mt-1 whitespace-pre-wrap wrap-anywhere leading-relaxed">{message.content}</p>
                    </li>
                  )
                })}
              </ol>
            )}
          </div>

          <form onSubmit={handleSubmit} className="border-t border-slate-200 p-4 sm:p-6">
            <label htmlFor="message" className="block text-sm font-semibold">Your message</label>
            <textarea
              id="message"
              rows={3}
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              readOnly={isSending}
              className="mt-2 block w-full resize-y rounded-xl border border-slate-300 bg-white px-3 py-2 focus-visible:outline-2 focus-visible:outline-indigo-600"
            />
            {error && (
              <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-800">
                {error} Your message is still in the box.
              </p>
            )}
            <div className="mt-3 flex justify-end">
              <button
                type="submit"
                disabled={isSending || !draft.trim()}
                className="rounded-lg bg-indigo-700 px-4 py-2 text-sm font-semibold text-white enabled:hover:bg-indigo-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 disabled:bg-slate-200 disabled:text-slate-600"
              >
                {isSending ? 'Sending...' : 'Send'}
              </button>
            </div>
          </form>
        </section>
      </div>
    </main>
  )
}
