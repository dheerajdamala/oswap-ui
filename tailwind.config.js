/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        obsidian: '#06090f',
        surface: '#0c121e',
        panel: '#101827',
        borderSubtle: '#1d2b44',
        cyberCyan: '#22d3ee',
        cyberBlue: '#3b82f6',
        cyberRed: '#ef4444',
        cyberAmber: '#f59e0b',
        cyberEmerald: '#10b981',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
    },
  },
  plugins: [],
};
