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
  question: string,
  onChunk: (chunk: string) => void,
  onComplete: () => void,
  onError: (error: any) => void
): Promise<void> {
  const token = localStorage.getItem('token')
  const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

  try {
    const response = await fetch(`${baseUrl}/chat/sessions/${sessionId}/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: token ? `Bearer ${token}` : '',
      },
      body: JSON.stringify({ question }),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body?.getReader()
    if (!reader) return

    const decoder = new TextDecoder()

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      const chunk = decoder.decode(value, { stream: true })
      const lines = chunk.split('\n')

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          if (data === '[DONE]') {
            onComplete()
          } else {
            onChunk(data)
          }
        }
      }
    }
  } catch (error) {
    onError(error)
  }
}