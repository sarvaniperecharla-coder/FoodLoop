
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],

  preview: {
    allowedHosts: [
      'resilient-charisma-production-942ac965.up.railway.app'
    ]
  }
})
