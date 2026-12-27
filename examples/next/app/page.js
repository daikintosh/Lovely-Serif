export default function Page() {
  return (
    <main style={{ maxWidth: '40em', margin: '10vh auto', padding: '1em', lineHeight: 1.8 }}>
      <h1 style={{ fontWeight: 400 }}>文字から、美しさを。</h1>
      <p lang="en">The first light after the rain. Tōkyō → Ōsaka</p>
      <p style={{ writingMode: 'vertical-rl', height: '12em' }}>あの坂の向こうに、海が見える。</p>
      <a href="/LICENSE">SIL Open Font License 1.1</a>
    </main>
  );
}
