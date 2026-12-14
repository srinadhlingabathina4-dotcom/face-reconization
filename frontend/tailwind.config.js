/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        forest: "#183f31",
        leaf: "#2f7652",
        lime: "#c5e28c",
        cream: "#f7f8f3",
        ink: "#1d2b24",
      },
      boxShadow: {
        soft: "0 16px 50px rgba(24, 63, 49, 0.08)",
      },
    },
  },
  plugins: [],
};
