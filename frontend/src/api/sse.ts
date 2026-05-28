export function createSSEConnection(
  url: string,
  onMessage: (data: any) => void,
  onError?: (error: Event) => void
): EventSource {
  const token = localStorage.getItem('token')
  const fullUrl = token ? `${url}?token=${token}` : url

  const eventSource = new EventSource(fullUrl)

  eventSource.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      onMessage(data)
    } catch {
      onMessage(event.data)
    }
  }

  eventSource.onerror = (error) => {
    if (onError) {
      onError(error)
    }
    eventSource.close()
  }

  return eventSource
}

export async function streamChat(
  sessionId: string,
  content: string,
  onChunk: (chunk: string) => void,
  onComplete: (sources?: any[]) => void,
  onError: (error: any) => void
): Promise<void> {
  const token = localStorage.getItem('token')
  const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

  try {
    const response = await fetch(`${baseUrl}/chat/sessions/${sessionId}/messages`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: token ? `Bearer ${token}` : '',
      },
      body: JSON.stringify({ content }),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body?.getReader()
    if (!reader) return

    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) {
        if (buffer.trim()) {
          for (const line of buffer.split('\n')) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6)
              try {
                const parsed = JSON.parse(data)
                if (parsed.done) {
                  onComplete(parsed.sources)
                } else if (parsed.content) {
                  onChunk(parsed.content)
                }
              } catch {
              }
            }
          }
        }
        break
      }

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          try {
            const parsed = JSON.parse(data)
            if (parsed.done) {
              onComplete(parsed.sources)
            } else if (parsed.error) {
              onError(new Error(parsed.error))
            } else if (parsed.content) {
              onChunk(parsed.content)
            }
          } catch {
            // ignore parse errors
          }
        }
      }
    }
  } catch (error) {
    onError(error)
  }
}