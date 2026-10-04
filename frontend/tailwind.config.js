/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        shield: {
          950: "#0F2A20",
          900: "#153A2B",
          800: "#1C4A37",
          700: "#256048",
          600: "#2F7859",
          100: "#E3EEE7",
        },
        cotton: {
          50: "#FFFEFB",
          100: "#FBF8F1",
          200: "#F3EDDF",
        },
        turmeric: {
          400: "#E3B24F",
          500: "#D9A441",
          600: "#B9832A",
        },
        soil: {
          500: "#7A4B29",
          700: "#4E301A",
        },
        sky: {
          400: "#6E9AAD",
          600: "#436577",
        },
        alert: {
          500: "#C1502E",
        },
      },
      fontFamily: {
        display: ["Fraunces", "serif"],
        body: ["Public Sans", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
      borderRadius: {
        xl2: "1.25rem",
      },
      boxShadow: {
        soft: "0 8px 30px rgba(21, 58, 43, 0.10)",
        card: "0 2px 12px rgba(21, 58, 43, 0.08)",
      },
      keyframes: {
        riseIn: {
          "0%": { opacity: 0, transform: "translateY(16px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
        pulseSoft: {
          "0%, 100%": { opacity: 1 },
          "50%": { opacity: 0.6 },
        },
        boll: {
          "0%,100%": { transform: "scale(1)" },
          "50%": { transform: "scale(1.04)" },
        },
        // Slow zoom on hero photos.
        kenburns: {
          "0%": { transform: "scale(1)" },
          "100%": { transform: "scale(1.12)" },
        },
        float: {
          "0%,100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-10px)" },
        },
        popIn: {
          "0%": { opacity: 0, transform: "scale(0.92) translateY(12px)" },
          "100%": { opacity: 1, transform: "scale(1) translateY(0)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
      },
      animation: {
        riseIn: "riseIn 0.7s ease-out both",
        pulseSoft: "pulseSoft 2s ease-in-out infinite",
        boll: "boll 3s ease-in-out infinite",
        kenburns: "kenburns 18s ease-out both",
        float: "float 4s ease-in-out infinite",
        popIn: "popIn 0.55s cubic-bezier(0.2, 0.8, 0.2, 1) both",
        shimmer: "shimmer 2.5s linear infinite",
      },
    },
  },
  plugins: [],
};
