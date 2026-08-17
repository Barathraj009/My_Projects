/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Base surfaces - cool paper, not warm cream
        paper: "#F4F6FA",
        surface: "#FFFFFF",
        // Ink - deep indigo-navy, used for nav/headers/primary text
        ink: {
          50: "#EEF1F8",
          100: "#D7DDEC",
          300: "#8C9AC2",
          500: "#3D4C79",
          700: "#1F2947",
          900: "#0F1730",
        },
        // Signal colors - kept semantically distinct from decorative accent
        safe: {
          50: "#E7F7F1",
          100: "#C3ECDD",
          400: "#1FA97C",
          500: "#128F68",
          600: "#0D7454",
        },
        threat: {
          50: "#FDECEA",
          100: "#F9CFC9",
          400: "#E85A45",
          500: "#D6432C",
          600: "#B23423",
        },
        flag: {
          // Amber "attention" accent - used sparingly for badges/highlights
          400: "#E3A83B",
          500: "#C98F24",
        },
      },
      fontFamily: {
        display: ["\"Space Grotesk\"", "system-ui", "sans-serif"],
        body: ["\"IBM Plex Sans\"", "system-ui", "sans-serif"],
        mono: ["\"IBM Plex Mono\"", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 48, 0.06), 0 8px 24px -12px rgba(15, 23, 48, 0.12)",
      },
      keyframes: {
        scan: {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(220%)" },
        },
      },
      animation: {
        scan: "scan 2.8s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
