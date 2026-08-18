/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#0a0e1a",
          900: "#0f1729",
          800: "#162037",
          700: "#1e2c4a",
          600: "#2a3d63",
        },
        indigo: {
          600: "#4338ca",
          500: "#4f46e5",
        },
        saffron: "#f5a623",
        leaf: "#1a9c6b",
      },
      fontFamily: {
        sans: ["Inter", "Noto Sans", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 4px 24px rgba(15, 23, 41, 0.06)",
        card: "0 2px 12px rgba(15, 23, 41, 0.08)",
      },
      borderRadius: {
        xl2: "1.25rem",
      },
    },
  },
  plugins: [],
};
