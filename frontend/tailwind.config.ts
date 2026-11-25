import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          navy: "#131921",
          orange: "#FF9900",
          "orange-hover": "#F08804",
        },
      },
    },
  },
  plugins: [],
};

export default config;
