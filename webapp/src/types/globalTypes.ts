/**
 * Sender type for chat messages
 */
export type MessageSender = 'user' | 'agent'

/**
 * Message type for chat application
 */
export interface ChatMessage {
  id: number
  type: 'text' | 'file'
  content: string
  file: string | null
  timestamp: string
  sender: MessageSender
}

/**
 * Props for ChatHeader component
 */
export interface ChatHeaderProps {
  title?: string
  subtitle?: string
  msModel?: boolean
  onToggleMsModel?: (checked: boolean) => void
}

/**
 * Props for ChatMessages component
 */
export interface ChatMessagesProps {
  messages: ChatMessage[]
}

/**
 * Props for FilePreview component
 */
export interface FilePreviewProps {
  file: File | null
  onRemove: () => void
}

/**
 * Props for MessageInput component
 */
export interface MessageInputProps {
  value: string
  onChange: (value: string) => void
  onSend: () => void
  onFileSelect: (e: React.ChangeEvent<HTMLInputElement>) => void
  loading: boolean
  disabled: boolean
}

/**
 * API request payload for message submission
 */
export interface MessagePayload {
  message?: string
  file?: File
}

/**
 * API response from message endpoint
 */
export interface MessageResponse {
  success: boolean
  message: string
  data?: unknown
}
