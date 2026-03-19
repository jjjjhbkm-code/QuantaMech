/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#00e5ff',
        accent:  '#ff6b35',
        dark:    '#0a0a0f',
        surface: '#111118',
        border:  '#2a2a3a',
      },
      fontFamily: {
        mono: ['Share Tech Mono', 'monospace'],
        body: ['Barlow', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
