/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#0f172a',
        panel: '#1e293b',
        accent: '#7c3aed',
        border: '#334155',
        success: '#10b981',
      }
    },
  },
  plugins: [],
}
