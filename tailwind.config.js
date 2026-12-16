/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./design-system.html",
    "./src/**/*.{html,js,ts}"
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      colors: {
        dyno: {
          preloader: '#0D0D0F',
          deep: '#1A1A1C',
          base: '#242424',
          surface: '#2E2E32',
          surface2: '#3A3A40',
          primary: '#F5F5F7',
          secondary: '#B8B8C0',
          muted: '#9A9AA4',
          ink: '#18181A',
          amber: '#FCC44B',
          amberHover: '#FFD270',
          purple: '#4C52FC',
          success: '#34D399',
          error: '#F87171',
          info: '#60A5FA',
        }
      },
      spacing: {
        // Escala estrita de 4px (já nativa no Tailwind, reforçada com aliases)
        '1': '4px',
        '2': '8px',
        '3': '12px',
        '4': '16px',
        '5': '20px',
        '6': '24px',
        '8': '32px',
        '10': '40px',
        '12': '48px',
        '16': '64px',
        '24': '96px',
        '32': '128px',
      },
      screens: {
        mobile: '360px',
        tablet: '768px',
        desktop: '1920px',
      },
      borderRadius: {
        sm: '8px',
        md: '12px',
        lg: '16px',
        xl: '24px',
      }
    }
  },
  plugins: []
};
