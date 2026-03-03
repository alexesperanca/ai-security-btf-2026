import { Box, Button, TextField, IconButton, CircularProgress } from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import AttachFileIcon from '@mui/icons-material/AttachFile';
import { useRef } from 'react';
import { MessageInputProps } from '../types/globalTypes';

function MessageInput({ value, onChange, onSend, onFileSelect, loading, disabled }: Readonly<MessageInputProps>) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleKeyPress = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <Box sx={{ display: 'flex', gap: 1, alignItems: 'flex-end' }}>
      <TextField
        fullWidth
        multiline
        maxRows={4}
        placeholder="Type a message..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyPress}
        disabled={loading}
        variant="outlined"
        size="small"
      />

      <input ref={fileInputRef} type="file" hidden onChange={onFileSelect} />

      <IconButton
        onClick={() => fileInputRef.current?.click()}
        disabled={loading}
        color="primary"
        title="Attach file">
        <AttachFileIcon />
      </IconButton>

      <Button
        variant="contained"
        endIcon={loading ? <CircularProgress size={20} /> : <SendIcon />}
        onClick={onSend}
        disabled={loading || disabled}
        sx={{ minWidth: 100 }}>
        Send
      </Button>
    </Box>
  );
}

export default MessageInput;
