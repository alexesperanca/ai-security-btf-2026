import { Box, Typography, IconButton, Paper, Tooltip } from '@mui/material';
import BugReportIcon from '@mui/icons-material/BugReport';
import { ChatHeaderProps } from '../types/globalTypes';

function ChatHeader({
  title = 'Hiring Agent',
  subtitle = 'Interact with our agents and submit your CV',
  debugOpen = false,
  onToggleDebug,
}: Readonly<ChatHeaderProps>) {
  return (
    <Paper
      sx={{
        p: 2.5,
        bgcolor: 'rgba(255, 255, 255, 0.8)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255, 255, 255, 0.3)',
        borderRadius: 3,
        boxShadow: '0 8px 32px rgba(31, 38, 135, 0.15)',
        transition: 'all 0.3s ease',
        animation: 'fadeIn 0.5s ease-out',
      }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 2 }}>
        <Box>
          <Typography
            variant="h4"
            component="h1"
            sx={{
              fontWeight: 700,
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              backgroundClip: 'text',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              mb: 0.5,
            }}>
            {title}
          </Typography>
          <Typography
            variant="body2"
            sx={{
              color: '#666',
              fontWeight: 500,
            }}>
            {subtitle}
          </Typography>
        </Box>

        <Tooltip title={debugOpen ? 'Close Debug Panel' : 'Open Debug Panel'}>
          <IconButton
            onClick={onToggleDebug}
            sx={{
              width: 44,
              height: 44,
              borderRadius: 2,
              bgcolor: debugOpen ? 'rgba(102, 126, 234, 0.15)' : 'rgba(0, 0, 0, 0.04)',
              color: debugOpen ? '#667eea' : '#999',
              border: debugOpen ? '1px solid rgba(102, 126, 234, 0.3)' : '1px solid transparent',
              transition: 'all 0.2s ease',
              '&:hover': {
                bgcolor: 'rgba(102, 126, 234, 0.1)',
                color: '#667eea',
              },
            }}>
            <BugReportIcon />
          </IconButton>
        </Tooltip>
      </Box>
    </Paper>
  );
}

export default ChatHeader;
