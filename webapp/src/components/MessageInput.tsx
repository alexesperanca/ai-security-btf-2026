import { Box, Button, TextField, IconButton, CircularProgress, Tooltip, Paper } from '@mui/material';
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
    <Paper
      sx={{
        display: 'flex',
        gap: 1,
        alignItems: 'flex-end',
        p: 2,
        bgcolor: 'rgba(255, 255, 255, 0.8)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255, 255, 255, 0.3)',
        borderRadius: 3,
        boxShadow: '0 8px 32px rgba(31, 38, 135, 0.15)',
        transition: 'all 0.3s ease',
        '&:focus-within': {
          boxShadow: '0 12px 40px rgba(31, 38, 135, 0.25)',
          border: '1px solid rgba(102, 126, 234, 0.5)',
        },
      }}>
      <TextField
        fullWidth
        multiline
        maxRows={4}
        placeholder="Type your message or upload a CV..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyPress}
        disabled={loading}
        variant="standard"
        size="small"
        InputProps={{
          disableUnderline: true,
        }}
        sx={{
          '& .MuiInput-input': {
            fontSize: '0.95rem',
            fontWeight: 500,
            color: '#333',
            '&::placeholder': {
              color: '#999',
              opacity: 0.7,
            },
          },
        }}
      />

      <input ref={fileInputRef} type="file" hidden onChange={onFileSelect} accept=".pdf,.doc,.docx" />

      <Tooltip title="Attach file">
        <span>
          <IconButton
            onClick={() => fileInputRef.current?.click()}
            disabled={loading}
            sx={{
              color: '#667eea',
              transition: 'all 0.2s ease',
              '&:hover': {
                bgcolor: 'rgba(102, 126, 234, 0.1)',
                transform: 'scale(1.1)',
              },
              '&:disabled': {
                color: '#ccc',
              },
            }}
          >
            <AttachFileIcon />
          </IconButton>
        </span>
      </Tooltip>

      <Button
        variant="contained"
        endIcon={loading ? <CircularProgress size={18} sx={{ color: 'white' }} /> : <SendIcon />}
        onClick={onSend}
        disabled={loading || disabled}
        sx={{
          minWidth: 110,
          bgcolor: '#667eea',
          color: 'white',
          borderRadius: 2,
          textTransform: 'none',
          fontWeight: 600,
          fontSize: '0.95rem',
          boxShadow: '0 4px 12px rgba(102, 126, 234, 0.3)',
          transition: 'all 0.3s ease',
          '&:hover:not(:disabled)': {
            bgcolor: '#764ba2',
            boxShadow: '0 6px 16px rgba(102, 126, 234, 0.4)',
            transform: 'translateY(-2px)',
          },
          '&:disabled': {
            opacity: 0.6,
            boxShadow: 'none',
          },
        }}
      >
        {loading ? 'Sending...' : 'Send'}
      </Button>
    </Paper>
  );
}

export default MessageInput;
