import localFont from 'next/font/local';

const lovely = localFont({
  src: './LovelySerif-Regular.woff2',
  weight: '400',
  style: 'normal',
  display: 'swap',
  adjustFontFallback: false,
  fallback: ['Hiragino Mincho ProN', 'Yu Mincho', 'serif'],
});

export default function Layout({ children }) {
  return <html lang="ja"><body className={lovely.className}>{children}</body></html>;
}
