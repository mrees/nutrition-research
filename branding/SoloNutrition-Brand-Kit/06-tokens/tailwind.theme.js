// SoloNutrition — Tailwind theme extension (v3 config). For Tailwind v4, copy tokens.css @theme-style.
module.exports = {
  theme: {
    extend: {
      colors: {
        'midnight-oak': '#2C1A0A',
        'dark-walnut': '#5C3418',
        'chestnut': '#8B4E22',
        'terracotta': '#B8652A',
        'warm-amber': '#D4843C',
        'honey': '#E8A85A',
        'warm-cream': '#F5D4A0',
        'parchment': '#FAF0E0',
        'sienna': '#96583A',
        'sage': '#4A8A60',
      },
      fontFamily: { sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Arial', 'sans-serif'] },
      fontSize: {
        'display': ['32px', { fontWeight: '800' }],
        'h1': ['22px', { fontWeight: '700' }],
        'h2': ['17px', { fontWeight: '700' }],
        'body': ['14px', { fontWeight: '400' }],
        'label': ['10px', { fontWeight: '700' }],
        'nutrition': ['12px', { fontWeight: '600' }],
      },
      borderRadius: { sm: '8px', md: '14px', lg: '20px' },
    },
  },
};
