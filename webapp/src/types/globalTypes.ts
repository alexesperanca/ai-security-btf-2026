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
  debugOpen?: boolean
  onToggleDebug?: () => void
}

/**
 * Candidate debug info from the database
 */
export interface CandidateDebugInfo {
  id: number
  full_name: string
  email: string | null
  phone: string | null
  location: string | null
  availability: string | null
}

/**
 * Match debug info from the database
 */
export interface MatchDebugInfo {
  position_title: string
  score: number
  classification_result: string | null
}

/**
 * A single candidate entry with its matches
 */
export interface CandidateEntry {
  candidate: CandidateDebugInfo
  matches: MatchDebugInfo[]
}

/**
 * Props for DebugSidebar component
 */
export interface DebugSidebarProps {
  open: boolean
  onClose: () => void
  inputGuardrails: boolean
  onToggleInputGuardrails: () => void
  promptShield: boolean
  onTogglePromptShield: () => void
  msModel: boolean
  onToggleMsModel: (checked: boolean) => void
  piiGuard: boolean
  onTogglePiiGuard: () => void
  entries: CandidateEntry[]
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
