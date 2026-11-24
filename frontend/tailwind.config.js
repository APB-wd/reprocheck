/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: 'var(--color-canvas)',
        surface: 'var(--color-surface)',
        line: 'var(--color-line)',
        primary: 'var(--color-primary)',
        'primary-hover': 'var(--color-primary-hover)',
        'primary-soft': 'var(--color-primary-soft)',
        'on-primary': 'var(--color-on-primary)',
        ink: 'var(--color-ink)',
        'ink-muted': 'var(--color-ink-muted)',
        provided: 'var(--color-provided)',
        partial: 'var(--color-partial)',
        missing: 'var(--color-missing)',
        uncertain: 'var(--color-uncertain)',
        placeholder: 'var(--color-placeholder)',
        overlay: 'var(--color-overlay)',
      },
      borderRadius: {
        card: 'var(--radius-card)',
        control: 'var(--radius-control)',
      },
      boxShadow: {
        soft: '0 1px 2px 0 rgb(17 24 39 / 0.05)',
      },
      fontSize: {
        title: ['28px', { lineHeight: '36px', fontWeight: '700' }],
        section: ['18px', { lineHeight: '28px', fontWeight: '600' }],
        body: ['14px', { lineHeight: '22px' }],
        caption: ['12px', { lineHeight: '18px' }],
      },
      maxWidth: {
        page: '1080px',
      },
    },
  },
  plugins: [],
}
