import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // Lets the app open through an HTTPS tunnel link (phone demos).
    allowedHosts: ['.trycloudflare.com', '.ngrok-free.app', '.ngrok-free.dev', '.ngrok.app'],
    // With VITE_API_BASE_URL left empty, API calls go to this server and are
    // passed on to the backend, so one link serves both.
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
