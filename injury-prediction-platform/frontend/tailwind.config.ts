import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-geist)", "system-ui", "sans-serif"],
      },
      colors: {
        ink: {
          50: "#f4f7f6",
          100: "#e4ece9",
          200: "#c5d6d0",
          700: "#2c3d38",
          800: "#1c2a26",
          900: "#101916",
        },
        risk: {
          low: "#1f7a4d",
          medium: "#b45309",
          high: "#b91c1c",
        },
      },
    },
  },
  plugins: [],
};

export default config;
