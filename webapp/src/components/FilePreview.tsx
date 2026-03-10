import { Box, Chip, Paper, Typography, IconButton, Tooltip } from '@mui/material'
import AttachFileIcon from '@mui/icons-material/AttachFile'
import CloseIcon from '@mui/icons-material/Close'
import { FilePreviewProps } from '../types/globalTypes'

function FilePreview({ file, onRemove }: Readonly<FilePreviewProps>) {
  if (!file) return null

  const fileSize = (file.size / 1024).toFixed(2)

  return (
    <Paper
      sx={{
        mb: 2,
        p: 1.5,
        bgcolor: 'rgba(170, 207, 238, 0.4)',
        border: '1px solid rgba(102, 126, 234, 0.3)',
        borderRadius: 2,
        display: 'flex',
        alignItems: 'center',
        gap: 1.5,
        animation: 'slideUp 0.3s ease-out',
        transition: 'all 0.2s ease',
        '&:hover': {
          bgcolor: 'rgba(102, 126, 234, 0.15)',
          boxShadow: '0 4px 12px rgba(102, 126, 234, 0.2)',
        },
      }}
    >
      <AttachFileIcon sx={{ color: '#667eea', fontSize: 24 }} />
      <Box sx={{ flex: 1, minWidth: 0 }}>
        <Typography variant="body2" sx={{ fontWeight: 600, color: '#333' }}>
          {file.name}
        </Typography>
        <Typography variant="caption">
          {fileSize} KB
        </Typography>
      </Box>
      <Tooltip title="Remove file">
        <IconButton
          size="small"
          onClick={onRemove}
          sx={{
            color: '#999',
            transition: 'all 0.2s ease',
            '&:hover': {
              color: '#f44336',
              bgcolor: 'rgba(244, 67, 54, 0.1)',
            },
          }}
        >
          <CloseIcon fontSize="small" />
        </IconButton>
      </Tooltip>
    </Paper>
  )
}

export default FilePreview
