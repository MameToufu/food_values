import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      colors: {
        brand: {
          50: "#f0fdf4",
          100: "#dcfce7",
          500: "#22c55e",
          600: "#16a34a",
          700: "#15803d",
        },
        accent: {
          500: "#f97316",
          600: "#ea580c",
        },
        up: "#ef4444",
        down: "#3b82f6",
      },
    },
  },
  plugins: [],
} satisfies Config;
