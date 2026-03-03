import { Box, Chip } from '@mui/material'
import AttachFileIcon from '@mui/icons-material/AttachFile'
import { FilePreviewProps } from '../types/globalTypes'

function FilePreview({ file, onRemove }: Readonly<FilePreviewProps>) {
  if (!file) return null

  return (
    <Box sx={{ mb: 2 }}>
      <Chip
        icon={<AttachFileIcon />}
        label={file.name}
        onDelete={onRemove}
        color="primary"
        variant="outlined"
      />
    </Box>
  )
}

export default FilePreview
