export function App() {
  return (
    <main className="shell">
      <section className="intro" aria-labelledby="product-title">
        <p className="eyebrow">TrustTTL</p>
        <h1 id="product-title">Human-governed alert tuning memory</h1>
        <p className="thesis">
          Every tuned alert needs a justification, every justification needs an
          expiration date, and only a human may renew the authority to keep the
          tuning active.
        </p>
        <div className="boundary" aria-label="Human approval boundary">
          <span>Agent finds and recommends</span>
          <span>Human renews authority</span>
        </div>
      </section>
    </main>
  );
}

