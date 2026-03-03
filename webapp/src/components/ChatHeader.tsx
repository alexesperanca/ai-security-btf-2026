import { Box, Typography } from '@mui/material';
import { ChatHeaderProps } from '../types/globalTypes';

function ChatHeader({
  title = 'Hiring Agent',
  subtitle = 'Interact with our agents and submit your CV',
}: Readonly<ChatHeaderProps>) {
  return (
    <Box sx={{ mb: 3 }}>
      <Typography variant="h4" component="h1" sx={{ fontWeight: 'bold' }}>
        {title}
      </Typography>
      <Typography variant="body2" color="textSecondary">
        {subtitle}
      </Typography>
    </Box>
  );
}

export default ChatHeader;
