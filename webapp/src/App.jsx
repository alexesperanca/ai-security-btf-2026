import { useState } from 'react'
import { Container, Box, Button, TextField, Typography, List, ListItem, ListItemText } from '@mui/material'
import './App.css'

function App() {
  const [items, setItems] = useState([])
  const [input, setInput] = useState('')

  const handleAddItem = () => {
    if (input.trim()) {
      setItems([...items, { id: Date.now(), name: input }])
      setInput('')
    }
  }

  const handleDeleteItem = (id) => {
    setItems(items.filter(item => item.id !== id))
  }

  return (
    <Container maxWidth="sm">
      <Box sx={{ py: 4 }}>
        <Typography variant="h3" component="h1" gutterBottom>
          AI Security WebApp
        </Typography>

        <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
          <TextField
            fullWidth
            placeholder="Enter item name"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleAddItem()}
          />
          <Button variant="contained" onClick={handleAddItem}>
            Add
          </Button>
        </Box>

        <List>
          {items.map((item) => (
            <ListItem
              key={item.id}
              secondaryAction={
                <Button
                  edge="end"
                  variant="outlined"
                  color="error"
                  onClick={() => handleDeleteItem(item.id)}
                >
                  Delete
                </Button>
              }
            >
              <ListItemText primary={item.name} />
            </ListItem>
          ))}
        </List>
      </Box>
    </Container>
  )
}

export default App
